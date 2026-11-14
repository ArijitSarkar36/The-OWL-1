"""Decimal-safe nutrition calculation and display formatting helpers."""

from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Iterable, Mapping

HUNDRED = Decimal("100")
ZERO = Decimal("0")
CAL_QUANT = Decimal("1")
MACRO_QUANT = Decimal("0.1")


def to_decimal(value: Any) -> Decimal:
    """Convert a numeric value or string cleanly into a Decimal."""
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def empty_totals() -> dict[str, Decimal]:
    """Return zeroed unrounded Decimal nutrition totals."""
    return {
        "calories": ZERO,
        "protein": ZERO,
        "carbs": ZERO,
        "fat": ZERO,
    }


def calculate_item_nutrition(
    quantity_g: Any,
    food: Mapping[str, Any],
) -> dict[str, Decimal]:
    """Calculate unrounded nutrition totals for one food entry in grams.

    Formula: contribution = (quantity_grams / 100) * nutrient_per_100g.
    """
    qty = to_decimal(quantity_g)
    factor = qty / HUNDRED
    return {
        "calories": factor * to_decimal(food["calories_per_100g"]),
        "protein": factor * to_decimal(food["protein_per_100g"]),
        "carbs": factor * to_decimal(food["carbs_per_100g"]),
        "fat": factor * to_decimal(food["fat_per_100g"]),
    }


def sum_nutrition(entries: Iterable[Mapping[str, Any]]) -> dict[str, Decimal]:
    """Sum unrounded nutrition values across multiple items or meals."""
    totals = empty_totals()
    for entry in entries:
        totals["calories"] += to_decimal(entry.get("calories", 0))
        totals["protein"] += to_decimal(entry.get("protein", 0))
        totals["carbs"] += to_decimal(entry.get("carbs", 0))
        totals["fat"] += to_decimal(entry.get("fat", 0))
    return totals


def format_nutrition(totals: Mapping[str, Any]) -> dict[str, Decimal]:
    """Round unrounded nutrition totals for display (0 dp calories, 1 dp macros)."""
    return {
        "calories": to_decimal(totals.get("calories", 0)).quantize(
            CAL_QUANT, rounding=ROUND_HALF_UP
        ),
        "protein": to_decimal(totals.get("protein", 0)).quantize(
            MACRO_QUANT, rounding=ROUND_HALF_UP
        ),
        "carbs": to_decimal(totals.get("carbs", 0)).quantize(
            MACRO_QUANT, rounding=ROUND_HALF_UP
        ),
        "fat": to_decimal(totals.get("fat", 0)).quantize(
            MACRO_QUANT, rounding=ROUND_HALF_UP
        ),
    }


def calculate_target_percentages(
    formatted_totals: Mapping[str, Decimal],
    targets: Mapping[str, int | float | Decimal],
) -> dict[str, int]:
    """Compute bounded 0-100 percentages against optional reference targets."""
    percentages: dict[str, int] = {}
    for key in ("calories", "protein", "carbs", "fat"):
        target = to_decimal(targets.get(key, 0))
        if target <= ZERO:
            percentages[key] = 0
        else:
            ratio = (to_decimal(formatted_totals.get(key, 0)) / target) * HUNDRED
            pct = int(ratio.quantize(CAL_QUANT, rounding=ROUND_HALF_UP))
            percentages[key] = max(0, min(100, pct))
    return percentages

