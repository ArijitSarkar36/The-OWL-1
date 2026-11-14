"""Route, authentication, authorization, CSRF, and schema verification tests."""

from datetime import date
from pathlib import Path
import re

from app import create_app
from config import Config, TestingConfig


def test_schema_contains_exact_five_tables():
    """Test case T-14: Verify schema defines strictly the 5 approved entities."""
    schema_path = Path(__file__).resolve().parent.parent / "database" / "schema.sql"
    sql_text = schema_path.read_text(encoding="utf-8")
    tables = re.findall(r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([a-z_]+)", sql_text, flags=re.IGNORECASE)
    assert tables == ["users", "foods", "meals", "meal_items", "workouts"]
    assert "image" not in sql_text.lower()
    assert "photo" not in sql_text.lower()


def test_unauthenticated_redirects_to_login():
    """Test case T-04: Protected routes redirect anonymous requests to /login."""
    app = create_app(TestingConfig)
    client = app.test_client()

    for path in ("/dashboard", "/foods", "/meals", "/meals/new", "/workouts", "/workouts/new", "/profile"):
        resp = client.get(path, follow_redirects=False)
        assert resp.status_code == 302
        assert "/login" in resp.headers["Location"]


def test_csrf_protection_blocks_missing_token():
    """Verify state-changing POST requests fail with 400 when CSRF is enabled and token missing."""
    class CsrfTestConfig(Config):
        TESTING = True
        CSRF_ENABLED = True
        SECRET_KEY = "csrf-test-secret"

    app = create_app(CsrfTestConfig)
    client = app.test_client()
    resp = client.post("/login", data={"email": "a@example.com", "password": "password123"})
    assert resp.status_code == 400


def test_user_cannot_edit_another_users_meal_or_workout(monkeypatch):
    """Test case T-05: Accessing another user's meal/workout ID returns 404."""
    app = create_app(TestingConfig)
    monkeypatch.setattr("app.routes.nutrition.get_meal_detail", lambda user_id, meal_id: None)
    monkeypatch.setattr("app.routes.nutrition.delete_meal", lambda user_id, meal_id: False)
    monkeypatch.setattr("app.routes.workouts.get_workout_by_id", lambda user_id, workout_id: None)
    monkeypatch.setattr("app.routes.workouts.delete_workout", lambda user_id, workout_id: False)

    client = app.test_client()
    with client.session_transaction() as sess:
        sess["user_id"] = 2
        sess["user_name"] = "User B"

    assert client.get("/meals/999/edit").status_code == 404
    assert client.post("/meals/999/delete").status_code == 404
    assert client.get("/workouts/999/edit").status_code == 404
    assert client.post("/workouts/999/delete").status_code == 404


def test_dashboard_new_user_empty_state(monkeypatch):
    """Test case T-13: New user sees zeroed metrics and helpful CTA empty state."""
    app = create_app(TestingConfig)

    monkeypatch.setattr(
        "app.routes.dashboard.get_daily_nutrition_totals",
        lambda uid, d: {"calories": 0, "protein": "0.0", "carbs": "0.0", "fat": "0.0"},
    )
    monkeypatch.setattr("app.routes.dashboard.get_meals_on_date", lambda uid, d: [])
    monkeypatch.setattr("app.routes.dashboard.get_workouts_on_date", lambda uid, d: [])
    monkeypatch.setattr("app.routes.dashboard.get_recent_meals", lambda uid, limit=5: [])
    monkeypatch.setattr("app.routes.dashboard.get_recent_workouts", lambda uid, limit=5: [])
    monkeypatch.setattr(
        "app.routes.dashboard.get_seven_day_calorie_history",
        lambda uid, d: [{"date": date.today(), "label": "Today", "calories": 0, "bar_pct": 0}],
    )
    monkeypatch.setattr(
        "app.routes.dashboard.get_seven_day_workout_summary",
        lambda uid, d: {
            "total_workouts": 0,
            "total_minutes": 0,
            "days": [{"date": date.today(), "label": "Today", "count": 0, "minutes": 0, "bar_pct": 0}],
        },
    )

    client = app.test_client()
    with client.session_transaction() as sess:
        sess["user_id"] = 1
        sess["user_name"] = "Aarav"

    resp = client.get("/dashboard")
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    assert "No meals or workouts recorded yet" in body


def test_safe_next_url_helper():
    """Verify open-redirect vectors are rejected by _is_safe_next_url."""
    from app.routes.auth import _is_safe_next_url

    assert _is_safe_next_url("/dashboard") is True
    assert _is_safe_next_url("/meals?date=2026-03-01") is True
    assert _is_safe_next_url("https://evil.com") is False
    assert _is_safe_next_url("//evil.com") is False
    assert _is_safe_next_url("/\\evil.com") is False
    assert _is_safe_next_url(None) is False
    assert _is_safe_next_url("") is False


def test_meals_and_workouts_reject_future_dates(monkeypatch):
    """Verify that querying future dates flashes an error and resets date."""
    app = create_app(TestingConfig)
    monkeypatch.setattr(
        "app.routes.nutrition.list_meals_for_user",
        lambda **kwargs: {"grouped_days": [], "page": 1, "total_pages": 1, "total_count": 0},
    )
    monkeypatch.setattr(
        "app.routes.workouts.list_workouts_for_user",
        lambda **kwargs: {"workouts": [], "page": 1, "total_pages": 1, "total_count": 0},
    )
    monkeypatch.setattr(
        "app.routes.workouts.get_seven_day_workout_summary",
        lambda uid, d: {"total_workouts": 0, "total_minutes": 0, "days": []},
    )

    client = app.test_client()
    with client.session_transaction() as sess:
        sess["user_id"] = 1
        sess["user_name"] = "Aarav"

    resp_meal = client.get("/meals?date=2099-01-01", follow_redirects=True)
    assert resp_meal.status_code == 200
    assert "Future dates cannot be selected." in resp_meal.get_data(as_text=True)

    resp_workout = client.get("/workouts?date=2099-01-01", follow_redirects=True)
    assert resp_workout.status_code == 200
    assert "Future dates cannot be selected." in resp_workout.get_data(as_text=True)

