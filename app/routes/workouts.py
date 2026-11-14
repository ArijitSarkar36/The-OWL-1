"""Workout logging and history CRUD routes."""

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
from app.services.workout_service import (
    create_workout,
    delete_workout,
    get_seven_day_workout_summary,
    get_workout_by_id,
    list_workouts_for_user,
    update_workout,
)
from app.utils.validators import WORKOUT_TYPE_PRESETS, parse_int, validate_workout_input

workouts_bp = Blueprint("workouts", __name__)


@workouts_bp.route("/workouts")
@login_required
def workouts():
    """List workout entries (newest first) with a 7-day activity summary."""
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
    listing = list_workouts_for_user(
        user_id=user_id,
        filter_date=filter_date,
        page=page,
        per_page=per_page,
    )
    summary_7d = get_seven_day_workout_summary(user_id, date.today())

    return render_template(
        "workouts/workouts.html",
        workouts=listing["workouts"],
        page=listing["page"],
        total_pages=listing["total_pages"],
        total_count=listing["total_count"],
        filter_date_str=raw_date,
        summary_7d=summary_7d,
        today_str=date.today().isoformat(),
    )


@workouts_bp.route("/workouts/new", methods=["GET", "POST"])
@login_required
def new_workout():
    """Log a new exercise entry."""
    user_id = int(session["user_id"])
    today_str = date.today().isoformat()
    form_data: dict[str, Any] = {
        "workout_date": today_str,
        "workout_type": "Upper Body",
        "custom_workout_type": "",
        "exercise_name": "",
        "sets": "",
        "reps": "",
        "weight_kg": "",
        "duration_minutes": "",
        "notes": "",
    }
    errors: dict[str, str] = {}

    if request.method == "POST":
        form_data = request.form.to_dict()
        cleaned, errors = validate_workout_input(form_data)
        if not errors:
            create_workout(user_id, cleaned)
            flash("Workout logged.", "success")
            return redirect(url_for("workouts.workouts"))

    return render_template(
        "workouts/workout_form.html",
        mode="create",
        workout_id=None,
        form_data=form_data,
        errors=errors,
        workout_presets=WORKOUT_TYPE_PRESETS,
        today_str=today_str,
    )


@workouts_bp.route("/workouts/<int:workout_id>/edit", methods=["GET", "POST"])
@login_required
def edit_workout(workout_id: int):
    """Edit a user-owned workout entry."""
    user_id = int(session["user_id"])
    workout = get_workout_by_id(user_id, workout_id)
    if workout is None:
        abort(404)

    today_str = date.today().isoformat()
    errors: dict[str, str] = {}

    if request.method == "POST":
        form_data = request.form.to_dict()
        cleaned, errors = validate_workout_input(form_data)
        if not errors:
            updated = update_workout(user_id, workout_id, cleaned)
            if not updated:
                abort(404)
            flash("Workout updated.", "success")
            return redirect(url_for("workouts.workouts"))
    else:
        stored_type = workout["workout_type"]
        if stored_type in WORKOUT_TYPE_PRESETS and stored_type != "Other":
            select_type = stored_type
            custom_type = ""
        else:
            select_type = "Other"
            custom_type = stored_type

        form_data = {
            "workout_date": workout["workout_date"].isoformat(),
            "workout_type": select_type,
            "custom_workout_type": custom_type,
            "exercise_name": workout["exercise_name"],
            "sets": "" if workout["sets"] is None else str(workout["sets"]),
            "reps": "" if workout["reps"] is None else str(workout["reps"]),
            "weight_kg": "" if workout["weight_kg"] is None else str(workout["weight_kg"]),
            "duration_minutes": str(workout["duration_minutes"]),
            "notes": workout["notes"] or "",
        }

    return render_template(
        "workouts/workout_form.html",
        mode="edit",
        workout_id=workout_id,
        form_data=form_data,
        errors=errors,
        workout_presets=WORKOUT_TYPE_PRESETS,
        today_str=today_str,
    )


@workouts_bp.route("/workouts/<int:workout_id>/delete", methods=["POST"])
@login_required
def remove_workout(workout_id: int):
    """Delete a user-owned workout entry via POST."""
    user_id = int(session["user_id"])
    deleted = delete_workout(user_id, workout_id)
    if not deleted:
        abort(404)
    flash("Workout deleted.", "success")
    return redirect(url_for("workouts.workouts"))

