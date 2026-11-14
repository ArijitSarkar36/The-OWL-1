"""Food catalogue, meal logging, and dynamic nutrition summary services."""

from datetime import date, timedelta
from decimal import Decimal
from typing import Any

from app.db import db_transaction, execute_write, query_all, query_one
from app.utils.nutrition import (
    calculate_item_nutrition,
    empty_totals,
    format_nutrition,
    sum_nutrition,
    to_decimal,
)


def list_foods(search_query: str = "") -> list[dict[str, Any]]:
    """Return all foods or foods matching a parameterized substring query."""
    term = search_query.strip()
    if term:
        return query_all(
            """
            SELECT food_id, food_name, calories_per_100g, protein_per_100g,
                   carbs_per_100g, fat_per_100g
            FROM foods
            WHERE food_name LIKE %s
            ORDER BY food_name ASC
            """,
            (f"%{term}%",),
        )
    return query_all(
        """
        SELECT food_id, food_name, calories_per_100g, protein_per_100g,
               carbs_per_100g, fat_per_100g
        FROM foods
        ORDER BY food_name ASC
        """
    )


def get_valid_food_ids(food_ids: list[int]) -> set[int]:
    """Return the subset of provided food IDs that exist in the foods table."""
    if not food_ids:
        return set()
    placeholders = ", ".join(["%s"] * len(food_ids))
    rows = query_all(
        f"SELECT food_id FROM foods WHERE food_id IN ({placeholders})",
        tuple(food_ids),
    )
    return {int(row["food_id"]) for row in rows}


def create_meal(
    user_id: int,
    meal_date: date,
    meal_type: str,
    items: list[dict[str, Any]],
) -> int:
    """Create a meal and its items inside one atomic database transaction."""
    with db_transaction() as cursor:
        cursor.execute(
            """
            INSERT INTO meals (user_id, meal_date, meal_type)
            VALUES (%s, %s, %s)
            """,
            (user_id, meal_date, meal_type),
        )
        meal_id = cursor.lastrowid
        item_rows = [
            (meal_id, item["food_id"], item["quantity_g"])
            for item in items
        ]
        cursor.executemany(
            """
            INSERT INTO meal_items (meal_id, food_id, quantity_g)
            VALUES (%s, %s, %s)
            """,
            item_rows,
        )
        return meal_id


def update_meal(
    user_id: int,
    meal_id: int,
    meal_date: date,
    meal_type: str,
    items: list[dict[str, Any]],
) -> bool:
    """Update a user-owned meal and replace its items inside one transaction."""
    with db_transaction() as cursor:
        cursor.execute(
            "SELECT meal_id FROM meals WHERE meal_id = %s AND user_id = %s",
            (meal_id, user_id),
        )
        if cursor.fetchone() is None:
            return False

        cursor.execute(
            """
            UPDATE meals
            SET meal_date = %s, meal_type = %s
            WHERE meal_id = %s AND user_id = %s
            """,
            (meal_date, meal_type, meal_id, user_id),
        )
        cursor.execute("DELETE FROM meal_items WHERE meal_id = %s", (meal_id,))
        item_rows = [
            (meal_id, item["food_id"], item["quantity_g"])
            for item in items
        ]
        cursor.executemany(
            """
            INSERT INTO meal_items (meal_id, food_id, quantity_g)
            VALUES (%s, %s, %s)
            """,
            item_rows,
        )
        return True


def delete_meal(user_id: int, meal_id: int) -> bool:
    """Delete a user-owned meal; child meal_items cascade automatically."""
    _, rowcount = execute_write(
        "DELETE FROM meals WHERE meal_id = %s AND user_id = %s",
        (meal_id, user_id),
    )
    return rowcount > 0


def _hydrate_meals(meal_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Fetch items for the given meals and calculate unrounded/formatted totals."""
    if not meal_rows:
        return []

    meal_ids = [int(row["meal_id"]) for row in meal_rows]
    placeholders = ", ".join(["%s"] * len(meal_ids))
    item_rows = query_all(
        f"""
        SELECT mi.meal_id, mi.food_id, mi.quantity_g,
               f.food_name, f.calories_per_100g, f.protein_per_100g,
               f.carbs_per_100g, f.fat_per_100g
        FROM meal_items mi
        JOIN foods f ON f.food_id = mi.food_id
        WHERE mi.meal_id IN ({placeholders})
        ORDER BY f.food_name ASC
        """,
        tuple(meal_ids),
    )

    items_by_meal: dict[int, list[dict[str, Any]]] = {mid: [] for mid in meal_ids}
    for row in item_rows:
        raw_nutrition = calculate_item_nutrition(row["quantity_g"], row)
        enriched = {
            **row,
            "raw_nutrition": raw_nutrition,
            "nutrition": format_nutrition(raw_nutrition),
        }
        items_by_meal[int(row["meal_id"])].append(enriched)

    hydrated: list[dict[str, Any]] = []
    for meal in meal_rows:
        mid = int(meal["meal_id"])
        meal_items = items_by_meal.get(mid, [])
        raw_totals = sum_nutrition(item["raw_nutrition"] for item in meal_items)
        hydrated.append(
            {
                **meal,
                "items": meal_items,
                "raw_totals": raw_totals,
                "totals": format_nutrition(raw_totals),
            }
        )
    return hydrated


def get_meal_detail(user_id: int, meal_id: int) -> dict[str, Any] | None:
    """Return one user-owned meal with its items and totals, or None."""
    meal = query_one(
        """
        SELECT meal_id, user_id, meal_date, meal_type, created_at
        FROM meals
        WHERE meal_id = %s AND user_id = %s
        """,
        (meal_id, user_id),
    )
    if meal is None:
        return None
    return _hydrate_meals([meal])[0]


def get_daily_nutrition_totals(user_id: int, target_date: date) -> dict[str, Decimal]:
    """Calculate a user's daily nutrition totals at query time using Decimal precision."""
    row = query_one(
        """
        SELECT
          COALESCE(SUM(mi.quantity_g / 100 * f.calories_per_100g), 0) AS calories,
          COALESCE(SUM(mi.quantity_g / 100 * f.protein_per_100g), 0)  AS protein,
          COALESCE(SUM(mi.quantity_g / 100 * f.carbs_per_100g), 0)    AS carbs,
          COALESCE(SUM(mi.quantity_g / 100 * f.fat_per_100g), 0)      AS fat
        FROM meals m
        JOIN meal_items mi ON mi.meal_id = m.meal_id
        JOIN foods f       ON f.food_id = mi.food_id
        WHERE m.user_id = %s AND m.meal_date = %s
        """,
        (user_id, target_date),
    )
    if row is None:
        return format_nutrition(empty_totals())
    return format_nutrition(row)


def _get_daily_totals_for_dates(
    user_id: int,
    dates: list[date],
) -> dict[date, dict[str, Decimal]]:
    """Fetch query-time daily totals for a list of dates in one SQL query."""
    if not dates:
        return {}
    placeholders = ", ".join(["%s"] * len(dates))
    rows = query_all(
        f"""
        SELECT
          m.meal_date,
          COALESCE(SUM(mi.quantity_g / 100 * f.calories_per_100g), 0) AS calories,
          COALESCE(SUM(mi.quantity_g / 100 * f.protein_per_100g), 0)  AS protein,
          COALESCE(SUM(mi.quantity_g / 100 * f.carbs_per_100g), 0)    AS carbs,
          COALESCE(SUM(mi.quantity_g / 100 * f.fat_per_100g), 0)      AS fat
        FROM meals m
        JOIN meal_items mi ON mi.meal_id = m.meal_id
        JOIN foods f       ON f.food_id = mi.food_id
        WHERE m.user_id = %s AND m.meal_date IN ({placeholders})
        GROUP BY m.meal_date
        """,
        (user_id, *dates),
    )
    return {row["meal_date"]: format_nutrition(row) for row in rows}


def list_meals_for_user(
    user_id: int,
    filter_date: date | None = None,
    page: int = 1,
    per_page: int = 12,
) -> dict[str, Any]:
    """Return paginated meals grouped by date with daily query-time totals."""
    page = max(1, page)
    offset = (page - 1) * per_page

    if filter_date is not None:
        count_row = query_one(
            "SELECT COUNT(*) AS total FROM meals WHERE user_id = %s AND meal_date = %s",
            (user_id, filter_date),
        )
        total_count = int(count_row["total"]) if count_row else 0
        meal_rows = query_all(
            """
            SELECT meal_id, user_id, meal_date, meal_type, created_at
            FROM meals
            WHERE user_id = %s AND meal_date = %s
            ORDER BY FIELD(meal_type, 'breakfast', 'lunch', 'dinner', 'snack'), meal_id ASC
            LIMIT %s OFFSET %s
            """,
            (user_id, filter_date, per_page, offset),
        )
    else:
        count_row = query_one(
            "SELECT COUNT(*) AS total FROM meals WHERE user_id = %s",
            (user_id,),
        )
        total_count = int(count_row["total"]) if count_row else 0
        meal_rows = query_all(
            """
            SELECT meal_id, user_id, meal_date, meal_type, created_at
            FROM meals
            WHERE user_id = %s
            ORDER BY meal_date DESC,
                     FIELD(meal_type, 'breakfast', 'lunch', 'dinner', 'snack'),
                     meal_id ASC
            LIMIT %s OFFSET %s
            """,
            (user_id, per_page, offset),
        )

    meals = _hydrate_meals(meal_rows)
    distinct_dates = list(dict.fromkeys(meal["meal_date"] for meal in meals))
    daily_totals_map = _get_daily_totals_for_dates(user_id, distinct_dates)

    grouped_days: list[dict[str, Any]] = []
    for day in distinct_dates:
        day_meals = [meal for meal in meals if meal["meal_date"] == day]
        grouped_days.append(
            {
                "date": day,
                "meals": day_meals,
                "totals": daily_totals_map.get(day, format_nutrition(empty_totals())),
            }
        )

    total_pages = max(1, (total_count + per_page - 1) // per_page)
    return {
        "grouped_days": grouped_days,
        "meals": meals,
        "total_count": total_count,
        "page": page,
        "total_pages": total_pages,
    }


def get_meals_on_date(user_id: int, target_date: date) -> list[dict[str, Any]]:
    """Return all meals logged by a user on a specific date, ordered by meal category."""
    rows = query_all(
        """
        SELECT meal_id, user_id, meal_date, meal_type, created_at
        FROM meals
        WHERE user_id = %s AND meal_date = %s
        ORDER BY FIELD(meal_type, 'breakfast', 'lunch', 'dinner', 'snack'), meal_id ASC
        """,
        (user_id, target_date),
    )
    return _hydrate_meals(rows)


def get_recent_meals(user_id: int, limit: int = 5) -> list[dict[str, Any]]:
    """Return the most recent meals for the dashboard."""
    rows = query_all(
        """
        SELECT meal_id, user_id, meal_date, meal_type, created_at
        FROM meals
        WHERE user_id = %s
        ORDER BY meal_date DESC, meal_id DESC
        LIMIT %s
        """,
        (user_id, limit),
    )
    return _hydrate_meals(rows)


def get_seven_day_calorie_history(user_id: int, end_date: date) -> list[dict[str, Any]]:
    """Return a 7-day calorie history ending on `end_date` with CSS bar percentages."""
    start_date = end_date - timedelta(days=6)
    rows = query_all(
        """
        SELECT
          m.meal_date,
          COALESCE(SUM(mi.quantity_g / 100 * f.calories_per_100g), 0) AS calories
        FROM meals m
        JOIN meal_items mi ON mi.meal_id = m.meal_id
        JOIN foods f       ON f.food_id = mi.food_id
        WHERE m.user_id = %s AND m.meal_date BETWEEN %s AND %s
        GROUP BY m.meal_date
        ORDER BY m.meal_date ASC
        """,
        (user_id, start_date, end_date),
    )
    by_date = {row["meal_date"]: format_nutrition({"calories": row["calories"]})["calories"] for row in rows}

    days: list[dict[str, Any]] = []
    max_cal = Decimal("0")
    for offset in range(7):
        day = start_date + timedelta(days=offset)
        cal = by_date.get(day, Decimal("0"))
        if cal > max_cal:
            max_cal = cal
        days.append(
            {
                "date": day,
                "label": day.strftime("%a %d"),
                "calories": cal,
            }
        )

    for entry in days:
        if max_cal > Decimal("0"):
            pct = int((to_decimal(entry["calories"]) / max_cal * Decimal("100")).to_integral_value())
        else:
            pct = 0
        entry["bar_pct"] = pct
    return days

