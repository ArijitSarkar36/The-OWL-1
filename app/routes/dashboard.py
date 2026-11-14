"""Dashboard overview route."""

from datetime import date

from flask import Blueprint, current_app, flash, render_template, request, session

from app.routes.auth import login_required
from app.services.nutrition_service import (
    get_daily_nutrition_totals,
    get_meals_on_date,
    get_recent_meals,
    get_seven_day_calorie_history,
)
from app.services.workout_service import (
    get_recent_workouts,
    get_seven_day_workout_summary,
    get_workouts_on_date,
)
from app.utils.nutrition import calculate_target_percentages

dashboard_bp = Blueprint("dashboard", __name__)


def _resolve_selected_date(raw_date: str | None) -> date:
    today = date.today()
    if not raw_date:
        return today
    try:
        parsed = date.fromisoformat(raw_date.strip())
    except ValueError:
        flash("Invalid date selected; showing today instead.", "error")
        return today
    if parsed > today:
        flash("Future dates are not tracked; showing today instead.", "error")
        return today
    return parsed


@dashboard_bp.route("/")
@dashboard_bp.route("/dashboard")
@login_required
def index():
    """Render the user's daily nutrition and workout overview."""
    user_id = int(session["user_id"])
    today = date.today()
    selected_date = _resolve_selected_date(request.args.get("date"))

    daily_totals = get_daily_nutrition_totals(user_id, selected_date)
    targets = current_app.config.get("DEFAULT_DAILY_TARGETS", {})
    target_pcts = calculate_target_percentages(daily_totals, targets)

    day_meals = get_meals_on_date(user_id, selected_date)
    day_workouts = get_workouts_on_date(user_id, selected_date)
    recent_meals = get_recent_meals(user_id, limit=5)
    recent_workouts = get_recent_workouts(user_id, limit=5)
    calorie_history = get_seven_day_calorie_history(user_id, selected_date)
    workout_7d = get_seven_day_workout_summary(user_id, selected_date)

    is_new_user = len(recent_meals) == 0 and len(recent_workouts) == 0
    day_workout_minutes = sum(int(w["duration_minutes"]) for w in day_workouts)

    return render_template(
        "dashboard.html",
        today=today,
        selected_date=selected_date,
        daily_totals=daily_totals,
        target_pcts=target_pcts,
        day_meals=day_meals,
        day_workouts=day_workouts,
        day_workout_minutes=day_workout_minutes,
        recent_meals=recent_meals,
        recent_workouts=recent_workouts,
        calorie_history=calorie_history,
        workout_7d=workout_7d,
        is_new_user=is_new_user,
    )

