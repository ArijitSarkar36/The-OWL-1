"""Server-side validation helpers covering auth, meals, and workouts."""

from datetime import date
from decimal import Decimal, InvalidOperation
import re
from typing import Any

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")

MEAL_TYPES: tuple[str, ...] = ("breakfast", "lunch", "dinner", "snack")
WORKOUT_TYPE_PRESETS: tuple[str, ...] = (
    "Upper Body",
    "Lower Body",
    "Full Body",
    "Calisthenics",
    "Armwrestling",
    "Cardio",
    "Other",
)

MIN_PASSWORD_LEN = 8
MAX_PASSWORD_LEN = 128
MAX_NAME_LEN = 100
MAX_EMAIL_LEN = 255
MAX_QUANTITY_G = Decimal("10000")
MAX_WORKOUT_TYPE_LEN = 50
MAX_EXERCISE_NAME_LEN = 100
MAX_SETS = 100
MAX_REPS = 1000
MAX_WEIGHT_KG = Decimal("1000")
MAX_DURATION_MIN = 1440
MAX_NOTES_LEN = 1000


def parse_decimal(value: Any) -> Decimal | None:
    """Safely parse a finite Decimal from form input, or return None."""
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    try:
        num = Decimal(text)
    except (InvalidOperation, ValueError):
        return None
    if not num.is_finite():
        return None
    return num


def parse_int(value: Any) -> int | None:
    """Safely parse a strict base-10 integer from form input, or return None."""
    if value is None:
        return None
    text = str(value).strip()
    if not text or not re.fullmatch(r"-?\d+", text):
        return None
    try:
        return int(text)
    except ValueError:
        return None


def parse_past_or_today_date(value: Any) -> tuple[date | None, str | None]:
    """Parse YYYY-MM-DD date string and disallow future dates."""
    text = str(value or "").strip()
    if not text:
        return None, "Date is required."
    try:
        parsed = date.fromisoformat(text)
    except ValueError:
        return None, "Enter a valid date (YYYY-MM-DD)."
    if parsed > date.today():
        return None, "Future dates are not allowed."
    return parsed, None


def validate_optional_body_metrics(
    height_raw: Any,
    weight_raw: Any,
) -> tuple[Decimal | None, Decimal | None, dict[str, str]]:
    """Validate optional height (cm) and weight (kg) fields."""
    errors: dict[str, str] = {}
    height_cm: Decimal | None = None
    weight_kg: Decimal | None = None

    height_text = str(height_raw or "").strip()
    if height_text:
        height_cm = parse_decimal(height_text)
        if height_cm is None or height_cm < Decimal("50") or height_cm > Decimal("300"):
            errors["height_cm"] = "Height must be between 50 and 300 cm."

    weight_text = str(weight_raw or "").strip()
    if weight_text:
        weight_kg = parse_decimal(weight_text)
        if weight_kg is None or weight_kg < Decimal("20") or weight_kg > Decimal("500"):
            errors["weight_kg"] = "Weight must be between 20 and 500 kg."

    return height_cm, weight_kg, errors


def validate_registration(form: dict[str, Any]) -> tuple[dict[str, Any], dict[str, str]]:
    """Validate user registration input."""
    errors: dict[str, str] = {}
    full_name = str(form.get("full_name", "")).strip()
    email = str(form.get("email", "")).strip().lower()
    password = str(form.get("password", ""))
    confirm_password = str(form.get("confirm_password", ""))

    if not full_name:
        errors["full_name"] = "Full name is required."
    elif len(full_name) > MAX_NAME_LEN:
        errors["full_name"] = f"Name must be {MAX_NAME_LEN} characters or fewer."

    if not email:
        errors["email"] = "Email address is required."
    elif len(email) > MAX_EMAIL_LEN or not EMAIL_RE.match(email):
        errors["email"] = "Enter a valid email address."

    if not password:
        errors["password"] = "Password is required."
    elif len(password) < MIN_PASSWORD_LEN:
        errors["password"] = f"Password must be at least {MIN_PASSWORD_LEN} characters."
    elif len(password) > MAX_PASSWORD_LEN:
        errors["password"] = f"Password must be {MAX_PASSWORD_LEN} characters or fewer."

    if confirm_password != password:
        errors["confirm_password"] = "Passwords do not match."

    height_cm, weight_kg, metric_errors = validate_optional_body_metrics(
        form.get("height_cm"), form.get("weight_kg")
    )
    errors.update(metric_errors)

    cleaned = {
        "full_name": full_name,
        "email": email,
        "password": password,
        "height_cm": height_cm,
        "weight_kg": weight_kg,
    }
    return cleaned, errors


def validate_login(form: dict[str, Any]) -> tuple[dict[str, str], dict[str, str]]:
    """Validate login form fields before credential lookup."""
    errors: dict[str, str] = {}
    email = str(form.get("email", "")).strip().lower()
    password = str(form.get("password", ""))

    if not email or not EMAIL_RE.match(email):
        errors["email"] = "Enter a valid email address."
    if not password:
        errors["password"] = "Password is required."

    return {"email": email, "password": password}, errors


def validate_profile_update(form: dict[str, Any]) -> tuple[dict[str, Any], dict[str, str]]:
    """Validate profile name and optional height/weight updates."""
    errors: dict[str, str] = {}
    full_name = str(form.get("full_name", "")).strip()

    if not full_name:
        errors["full_name"] = "Full name is required."
    elif len(full_name) > MAX_NAME_LEN:
        errors["full_name"] = f"Name must be {MAX_NAME_LEN} characters or fewer."

    height_cm, weight_kg, metric_errors = validate_optional_body_metrics(
        form.get("height_cm"), form.get("weight_kg")
    )
    errors.update(metric_errors)

    return {
        "full_name": full_name,
        "height_cm": height_cm,
        "weight_kg": weight_kg,
    }, errors


def validate_password_change(form: dict[str, Any]) -> tuple[dict[str, str], dict[str, str]]:
    """Validate password change inputs."""
    errors: dict[str, str] = {}
    current_password = str(form.get("current_password", ""))
    new_password = str(form.get("new_password", ""))
    confirm_password = str(form.get("confirm_password", ""))

    if not current_password:
        errors["current_password"] = "Current password is required."

    if not new_password:
        errors["new_password"] = "New password is required."
    elif len(new_password) < MIN_PASSWORD_LEN:
        errors["new_password"] = f"New password must be at least {MIN_PASSWORD_LEN} characters."
    elif len(new_password) > MAX_PASSWORD_LEN:
        errors["new_password"] = f"New password must be {MAX_PASSWORD_LEN} characters or fewer."

    if confirm_password != new_password:
        errors["confirm_password"] = "New passwords do not match."

    return {
        "current_password": current_password,
        "new_password": new_password,
    }, errors


def validate_meal_input(
    meal_date_str: Any,
    meal_type: Any,
    food_ids_raw: list[Any],
    quantities_raw: list[Any],
    valid_food_ids: set[int] | None = None,
) -> tuple[dict[str, Any], dict[str, str]]:
    """Validate meal header and dynamic food rows."""
    errors: dict[str, str] = {}

    parsed_date, date_error = parse_past_or_today_date(meal_date_str)
    if date_error:
        errors["meal_date"] = date_error

    normalized_type = str(meal_type or "").strip().lower()
    if normalized_type not in MEAL_TYPES:
        errors["meal_type"] = "Select a valid meal category (breakfast, lunch, dinner, or snack)."

    items: list[dict[str, Any]] = []
    seen_food_ids: set[int] = set()
    row_count = max(len(food_ids_raw), len(quantities_raw))

    if row_count == 0:
        errors["items"] = "Add at least one food item with a positive quantity in grams."
    else:
        for idx in range(row_count):
            raw_fid = food_ids_raw[idx] if idx < len(food_ids_raw) else ""
            raw_qty = quantities_raw[idx] if idx < len(quantities_raw) else ""

            fid_text = str(raw_fid or "").strip()
            qty_text = str(raw_qty or "").strip()
            if not fid_text and not qty_text:
                continue

            fid = parse_int(fid_text)
            if fid is None or fid <= 0:
                errors["items"] = f"Row {idx + 1}: select a valid food item."
                break
            if valid_food_ids is not None and fid not in valid_food_ids:
                errors["items"] = f"Row {idx + 1}: selected food does not exist in catalogue."
                break
            if fid in seen_food_ids:
                errors["items"] = "Duplicate foods in the same meal are not allowed; combine their grams instead."
                break

            qty = parse_decimal(qty_text)
            if qty is None or qty <= Decimal("0") or qty > MAX_QUANTITY_G:
                errors["items"] = (
                    f"Row {idx + 1}: quantity must be greater than 0 and at most {MAX_QUANTITY_G} g."
                )
                break

            seen_food_ids.add(fid)
            items.append({"food_id": fid, "quantity_g": qty.quantize(Decimal("0.01"))})

        if "items" not in errors and not items:
            errors["items"] = "Add at least one food item with a positive quantity in grams."

    return {
        "meal_date": parsed_date,
        "meal_type": normalized_type,
        "items": items,
    }, errors


def validate_workout_input(form: dict[str, Any]) -> tuple[dict[str, Any], dict[str, str]]:
    """Validate workout form inputs covering both preset/custom types and exercise details."""
    errors: dict[str, str] = {}

    parsed_date, date_error = parse_past_or_today_date(form.get("workout_date"))
    if date_error:
        errors["workout_date"] = date_error

    type_select = str(form.get("workout_type", "")).strip()
    custom_type = str(form.get("custom_workout_type", "")).strip()

    if type_select not in WORKOUT_TYPE_PRESETS:
        errors["workout_type"] = "Select a valid workout type."
        resolved_type = ""
    elif type_select == "Other":
        if not custom_type:
            errors["custom_workout_type"] = "Specify a custom workout type when 'Other' is selected."
            resolved_type = ""
        elif len(custom_type) > MAX_WORKOUT_TYPE_LEN:
            errors["custom_workout_type"] = (
                f"Custom workout type must be {MAX_WORKOUT_TYPE_LEN} characters or fewer."
            )
            resolved_type = ""
        else:
            resolved_type = custom_type
    else:
        resolved_type = type_select

    exercise_name = str(form.get("exercise_name", "")).strip()
    if not exercise_name:
        errors["exercise_name"] = "Exercise or activity name is required."
    elif len(exercise_name) > MAX_EXERCISE_NAME_LEN:
        errors["exercise_name"] = (
            f"Exercise name must be {MAX_EXERCISE_NAME_LEN} characters or fewer."
        )

    sets_val: int | None = None
    sets_text = str(form.get("sets", "")).strip()
    if sets_text:
        sets_val = parse_int(sets_text)
        if sets_val is None or sets_val < 1 or sets_val > MAX_SETS:
            errors["sets"] = f"Sets must be a whole number between 1 and {MAX_SETS}."

    reps_val: int | None = None
    reps_text = str(form.get("reps", "")).strip()
    if reps_text:
        reps_val = parse_int(reps_text)
        if reps_val is None or reps_val < 1 or reps_val > MAX_REPS:
            errors["reps"] = f"Reps must be a whole number between 1 and {MAX_REPS}."

    weight_val: Decimal | None = None
    weight_text = str(form.get("weight_kg", "")).strip()
    if weight_text:
        weight_val = parse_decimal(weight_text)
        if weight_val is None or weight_val < Decimal("0") or weight_val > MAX_WEIGHT_KG:
            errors["weight_kg"] = f"Weight must be between 0 and {MAX_WEIGHT_KG} kg."
        else:
            weight_val = weight_val.quantize(Decimal("0.01"))

    duration_val = parse_int(form.get("duration_minutes"))
    if duration_val is None or duration_val < 1 or duration_val > MAX_DURATION_MIN:
        errors["duration_minutes"] = (
            f"Duration must be a whole number between 1 and {MAX_DURATION_MIN} minutes."
        )

    notes = str(form.get("notes", "")).strip()
    if len(notes) > MAX_NOTES_LEN:
        errors["notes"] = f"Notes must be {MAX_NOTES_LEN} characters or fewer."

    return {
        "workout_date": parsed_date,
        "workout_type": resolved_type,
        "exercise_name": exercise_name,
        "sets": sets_val,
        "reps": reps_val,
        "weight_kg": weight_val,
        "duration_minutes": duration_val,
        "notes": notes or None,
    }, errors

