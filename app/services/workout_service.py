"""Workout logging and activity summary services."""

from datetime import date, timedelta
from typing import Any

from app.db import execute_write, query_all, query_one


def create_workout(user_id: int, data: dict[str, Any]) -> int:
    """Insert a new exercise entry for the logged-in user and return workout_id."""
    workout_id, _ = execute_write(
        """
        INSERT INTO workouts (
          user_id, workout_date, workout_type, exercise_name,
          sets, reps, weight_kg, duration_minutes, notes
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            user_id,
            data["workout_date"],
            data["workout_type"],
            data["exercise_name"],
            data["sets"],
            data["reps"],
            data["weight_kg"],
            data["duration_minutes"],
            data["notes"],
        ),
    )
    return workout_id


def get_workout_by_id(user_id: int, workout_id: int) -> dict[str, Any] | None:
    """Fetch a single workout owned by `user_id`, or return None."""
    return query_one(
        """
        SELECT workout_id, user_id, workout_date, workout_type, exercise_name,
               sets, reps, weight_kg, duration_minutes, notes, created_at
        FROM workouts
        WHERE workout_id = %s AND user_id = %s
        """,
        (workout_id, user_id),
    )


def update_workout(user_id: int, workout_id: int, data: dict[str, Any]) -> bool:
    """Update a user-owned workout entry; return False if record is missing/not owned."""
    existing = get_workout_by_id(user_id, workout_id)
    if existing is None:
        return False

    execute_write(
        """
        UPDATE workouts
        SET workout_date = %s,
            workout_type = %s,
            exercise_name = %s,
            sets = %s,
            reps = %s,
            weight_kg = %s,
            duration_minutes = %s,
            notes = %s
        WHERE workout_id = %s AND user_id = %s
        """,
        (
            data["workout_date"],
            data["workout_type"],
            data["exercise_name"],
            data["sets"],
            data["reps"],
            data["weight_kg"],
            data["duration_minutes"],
            data["notes"],
            workout_id,
            user_id,
        ),
    )
    return True


def delete_workout(user_id: int, workout_id: int) -> bool:
    """Delete a user-owned workout entry."""
    _, rowcount = execute_write(
        "DELETE FROM workouts WHERE workout_id = %s AND user_id = %s",
        (workout_id, user_id),
    )
    return rowcount > 0


def list_workouts_for_user(
    user_id: int,
    filter_date: date | None = None,
    page: int = 1,
    per_page: int = 12,
) -> dict[str, Any]:
    """Return paginated workout history for the user, newest first."""
    page = max(1, page)
    offset = (page - 1) * per_page

    if filter_date is not None:
        count_row = query_one(
            "SELECT COUNT(*) AS total FROM workouts WHERE user_id = %s AND workout_date = %s",
            (user_id, filter_date),
        )
        total_count = int(count_row["total"]) if count_row else 0
        workouts = query_all(
            """
            SELECT workout_id, user_id, workout_date, workout_type, exercise_name,
                   sets, reps, weight_kg, duration_minutes, notes, created_at
            FROM workouts
            WHERE user_id = %s AND workout_date = %s
            ORDER BY workout_date DESC, workout_id DESC
            LIMIT %s OFFSET %s
            """,
            (user_id, filter_date, per_page, offset),
        )
    else:
        count_row = query_one(
            "SELECT COUNT(*) AS total FROM workouts WHERE user_id = %s",
            (user_id,),
        )
        total_count = int(count_row["total"]) if count_row else 0
        workouts = query_all(
            """
            SELECT workout_id, user_id, workout_date, workout_type, exercise_name,
                   sets, reps, weight_kg, duration_minutes, notes, created_at
            FROM workouts
            WHERE user_id = %s
            ORDER BY workout_date DESC, workout_id DESC
            LIMIT %s OFFSET %s
            """,
            (user_id, per_page, offset),
        )

    total_pages = max(1, (total_count + per_page - 1) // per_page)
    return {
        "workouts": workouts,
        "total_count": total_count,
        "page": page,
        "total_pages": total_pages,
    }


def get_workouts_on_date(user_id: int, target_date: date) -> list[dict[str, Any]]:
    """Return all workout entries logged on a specific date."""
    return query_all(
        """
        SELECT workout_id, user_id, workout_date, workout_type, exercise_name,
               sets, reps, weight_kg, duration_minutes, notes, created_at
        FROM workouts
        WHERE user_id = %s AND workout_date = %s
        ORDER BY workout_id DESC
        """,
        (user_id, target_date),
    )


def get_recent_workouts(user_id: int, limit: int = 5) -> list[dict[str, Any]]:
    """Return the most recent workout entries for the dashboard."""
    return query_all(
        """
        SELECT workout_id, user_id, workout_date, workout_type, exercise_name,
               sets, reps, weight_kg, duration_minutes, notes, created_at
        FROM workouts
        WHERE user_id = %s
        ORDER BY workout_date DESC, workout_id DESC
        LIMIT %s
        """,
        (user_id, limit),
    )


def get_seven_day_workout_summary(user_id: int, end_date: date) -> dict[str, Any]:
    """Compute workout count, total minutes, and daily CSS bar series for the last 7 days."""
    start_date = end_date - timedelta(days=6)
    rows = query_all(
        """
        SELECT
          workout_date,
          COUNT(*) AS workout_count,
          COALESCE(SUM(duration_minutes), 0) AS total_minutes
        FROM workouts
        WHERE user_id = %s AND workout_date BETWEEN %s AND %s
        GROUP BY workout_date
        ORDER BY workout_date ASC
        """,
        (user_id, start_date, end_date),
    )
    by_date = {
        row["workout_date"]: {
            "count": int(row["workout_count"]),
            "minutes": int(row["total_minutes"]),
        }
        for row in rows
    }

    days: list[dict[str, Any]] = []
    total_workouts = 0
    total_minutes = 0
    max_minutes = 0

    for offset in range(7):
        day = start_date + timedelta(days=offset)
        stats = by_date.get(day, {"count": 0, "minutes": 0})
        total_workouts += stats["count"]
        total_minutes += stats["minutes"]
        if stats["minutes"] > max_minutes:
            max_minutes = stats["minutes"]
        days.append(
            {
                "date": day,
                "label": day.strftime("%a %d"),
                "count": stats["count"],
                "minutes": stats["minutes"],
            }
        )

    for entry in days:
        entry["bar_pct"] = (
            round((entry["minutes"] / max_minutes) * 100) if max_minutes > 0 else 0
        )

    return {
        "total_workouts": total_workouts,
        "total_minutes": total_minutes,
        "days": days,
    }

