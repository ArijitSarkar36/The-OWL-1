"""Food catalogue and meal logging CRUD routes."""

from datetime import date
from typing import Any

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app.routes.auth import login_required
from app.services.nutrition_service import (
    create_meal,
    delete_meal,
    get_daily_nutrition_totals,
    get_meal_detail,
    get_valid_food_ids,
    list_foods,
    list_meals_for_user,
    update_meal,
)
from app.utils.validators import MEAL_TYPES, parse_int, validate_meal_input

nutrition_bp = Blueprint("nutrition", __name__)


def _serialize_foods_for_js(foods: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "food_id": int(f["food_id"]),
            "food_name": f["food_name"],
            "calories_per_100g": str(f["calories_per_100g"]),
            "protein_per_100g": str(f["protein_per_100g"]),
            "carbs_per_100g": str(f["carbs_per_100g"]),
            "fat_per_100g": str(f["fat_per_100g"]),
        }
        for f in foods
    ]


@nutrition_bp.route("/foods")
@login_required
def foods():
    """Display the shared per-100g food catalogue with parameterized search."""
    search_query = request.args.get("q", "").strip()
    food_rows = list_foods(search_query)
    return render_template(
        "nutrition/foods.html",
        foods=food_rows,
        search_query=search_query,
    )


@nutrition_bp.route("/meals")
@login_required
def meals():
    """Display meal history with optional date filter and daily totals."""
    user_id = int(session["user_id"])
    raw_date = request.args.get("date", "").strip()
    filter_date: date | None = None
    if raw_date:
        try:
            parsed_d = date.fromisoformat(raw_date)
            if parsed_d > date.today():
                flash("Future dates cannot be selected.", "error")
                raw_date = ""
            else:
                filter_date = parsed_d
        except ValueError:
            flash("Invalid filter date ignored.", "error")
            raw_date = ""

    page = parse_int(request.args.get("page")) or 1
    per_page = int(current_app.config.get("ITEMS_PER_PAGE", 12))
    listing = list_meals_for_user(
        user_id=user_id,
        filter_date=filter_date,
        page=page,
        per_page=per_page,
    )

    selected_day_totals = (
        get_daily_nutrition_totals(user_id, filter_date)
        if filter_date is not None
        else None
    )

    return render_template(
        "nutrition/meals.html",
        grouped_days=listing["grouped_days"],
        page=listing["page"],
        total_pages=listing["total_pages"],
        total_count=listing["total_count"],
        filter_date_str=raw_date,
        filter_date=filter_date,
        selected_day_totals=selected_day_totals,
        today_str=date.today().isoformat(),
    )


def _extract_submitted_rows(food_ids: list[str], quantities: list[str]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    count = max(len(food_ids), len(quantities))
    for i in range(count):
        fid = food_ids[i] if i < len(food_ids) else ""
        qty = quantities[i] if i < len(quantities) else ""
        rows.append({"food_id": fid, "quantity_g": qty})
    return rows or [{"food_id": "", "quantity_g": ""}]


def _process_meal_form() -> tuple[dict[str, Any], dict[str, Any], dict[str, str]]:
    """Extract, parse, and validate submitted meal form data."""
    food_ids_raw = request.form.getlist("food_id")
    quantities_raw = request.form.getlist("quantity_g")
    form_data = {
        "meal_date": request.form.get("meal_date", ""),
        "meal_type": request.form.get("meal_type", ""),
        "rows": _extract_submitted_rows(food_ids_raw, quantities_raw),
    }

    candidate_ids = [
        fid for fid in (parse_int(x) for x in food_ids_raw) if fid is not None and fid > 0
    ]
    valid_ids = get_valid_food_ids(candidate_ids)

    cleaned, errors = validate_meal_input(
        meal_date_str=form_data["meal_date"],
        meal_type=form_data["meal_type"],
        food_ids_raw=food_ids_raw,
        quantities_raw=quantities_raw,
        valid_food_ids=valid_ids,
    )
    return form_data, cleaned, errors


@nutrition_bp.route("/meals/new", methods=["GET", "POST"])
@login_required
def new_meal():
    """Create a new meal with one or more foods."""
    user_id = int(session["user_id"])
    all_foods = list_foods()
    today_str = date.today().isoformat()

    form_data: dict[str, Any] = {
        "meal_date": today_str,
        "meal_type": "breakfast",
        "rows": [{"food_id": "", "quantity_g": ""}],
    }
    errors: dict[str, str] = {}

    if request.method == "POST":
        form_data, cleaned, errors = _process_meal_form()
        if not errors:
            create_meal(
                user_id=user_id,
                meal_date=cleaned["meal_date"],
                meal_type=cleaned["meal_type"],
                items=cleaned["items"],
            )
            flash("Meal saved and nutrition totals updated.", "success")
            return redirect(url_for("nutrition.meals"))

    return render_template(
        "nutrition/meal_form.html",
        mode="create",
        meal_id=None,
        form_data=form_data,
        errors=errors,
        meal_types=MEAL_TYPES,
        foods=all_foods,
        foods_json=_serialize_foods_for_js(all_foods),
        today_str=today_str,
    )


@nutrition_bp.route("/meals/<int:meal_id>/edit", methods=["GET", "POST"])
@login_required
def edit_meal(meal_id: int):
    """Edit a user-owned meal and its food items."""
    user_id = int(session["user_id"])
    meal = get_meal_detail(user_id, meal_id)
    if meal is None:
        abort(404)

    all_foods = list_foods()
    today_str = date.today().isoformat()
    errors: dict[str, str] = {}

    if request.method == "POST":
        form_data, cleaned, errors = _process_meal_form()
        if not errors:
            updated = update_meal(
                user_id=user_id,
                meal_id=meal_id,
                meal_date=cleaned["meal_date"],
                meal_type=cleaned["meal_type"],
                items=cleaned["items"],
            )
            if not updated:
                abort(404)
            flash("Meal updated.", "success")
            return redirect(url_for("nutrition.meals"))
    else:
        form_data = {
            "meal_date": meal["meal_date"].isoformat(),
            "meal_type": meal["meal_type"],
            "rows": [
                {
                    "food_id": str(item["food_id"]),
                    "quantity_g": str(item["quantity_g"]),
                }
                for item in meal["items"]
            ]
            or [{"food_id": "", "quantity_g": ""}],
        }

    return render_template(
        "nutrition/meal_form.html",
        mode="edit",
        meal_id=meal_id,
        form_data=form_data,
        errors=errors,
        meal_types=MEAL_TYPES,
        foods=all_foods,
        foods_json=_serialize_foods_for_js(all_foods),
        today_str=today_str,
    )


@nutrition_bp.route("/meals/<int:meal_id>/delete", methods=["POST"])
@login_required
def remove_meal(meal_id: int):
    """Delete a user-owned meal via POST."""
    user_id = int(session["user_id"])
    deleted = delete_meal(user_id, meal_id)
    if not deleted:
        abort(404)
    flash("Meal deleted.", "success")
    return redirect(url_for("nutrition.meals"))

