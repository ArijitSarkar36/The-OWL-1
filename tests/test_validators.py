"""Unit tests for all server-side validation rules (PRD Section 14)."""

from datetime import date, timedelta
from decimal import Decimal

from app.utils.validators import (
    validate_meal_input,
    validate_registration,
    validate_workout_input,
)


def test_registration_validation_valid_and_invalid():
    cleaned, errors = validate_registration(
        {
            "full_name": "  Meera Nair  ",
            "email": "  MEERA@Example.COM ",
            "password": "StrongPassword123",
            "confirm_password": "StrongPassword123",
            "height_cm": "165.5",
            "weight_kg": "58",
        }
    )
    assert errors == {}
    assert cleaned["full_name"] == "Meera Nair"
    assert cleaned["email"] == "meera@example.com"
    assert cleaned["height_cm"] == Decimal("165.5")
    assert cleaned["weight_kg"] == Decimal("58")

    _, bad_errors = validate_registration(
        {
            "full_name": "",
            "email": "not-an-email",
            "password": "short",
            "confirm_password": "mismatch",
            "height_cm": "10",
            "weight_kg": "999",
        }
    )
    assert set(bad_errors.keys()) == {
        "full_name",
        "email",
        "password",
        "confirm_password",
        "height_cm",
        "weight_kg",
    }


def test_meal_validation_rejects_bad_quantities_duplicates_and_future_dates():
    today = date.today().isoformat()
    tomorrow = (date.today() + timedelta(days=1)).isoformat()

    # T-08: quantity 0, -5, "abc"
    for bad_qty in ("0", "-5", "abc", "10001"):
        _, errors = validate_meal_input(
            meal_date_str=today,
            meal_type="lunch",
            food_ids_raw=["1"],
            quantities_raw=[bad_qty],
            valid_food_ids={1},
        )
        assert "items" in errors

    # Duplicate foods in same meal rejected
    _, dup_errors = validate_meal_input(
        meal_date_str=today,
        meal_type="dinner",
        food_ids_raw=["1", "1"],
        quantities_raw=["100", "50"],
        valid_food_ids={1},
    )
    assert "items" in dup_errors

    # Future date rejected
    _, future_errors = validate_meal_input(
        meal_date_str=tomorrow,
        meal_type="breakfast",
        food_ids_raw=["1"],
        quantities_raw=["100"],
        valid_food_ids={1},
    )
    assert "meal_date" in future_errors

    # Valid meal accepted
    cleaned, ok_errors = validate_meal_input(
        meal_date_str=today,
        meal_type="snack",
        food_ids_raw=["1", "2"],
        quantities_raw=["150", "45.5"],
        valid_food_ids={1, 2},
    )
    assert ok_errors == {}
    assert len(cleaned["items"]) == 2
    assert cleaned["items"][1]["quantity_g"] == Decimal("45.50")


def test_workout_validation_preset_and_custom_other():
    today = date.today().isoformat()

    cleaned, errors = validate_workout_input(
        {
            "workout_date": today,
            "workout_type": "Other",
            "custom_workout_type": "Grip Endurance",
            "exercise_name": "Plate Pinch Hold",
            "sets": "4",
            "reps": "1",
            "weight_kg": "20",
            "duration_minutes": "35",
            "notes": "Timed holds",
        }
    )
    assert errors == {}
    assert cleaned["workout_type"] == "Grip Endurance"
    assert cleaned["sets"] == 4
    assert cleaned["weight_kg"] == Decimal("20.00")

    _, missing_custom = validate_workout_input(
        {
            "workout_date": today,
            "workout_type": "Other",
            "custom_workout_type": "",
            "exercise_name": "Stretching",
            "duration_minutes": "15",
        }
    )
    assert "custom_workout_type" in missing_custom

    _, bad_duration = validate_workout_input(
        {
            "workout_date": today,
            "workout_type": "Cardio",
            "exercise_name": "Running",
            "duration_minutes": "0",
        }
    )
    assert "duration_minutes" in bad_duration

