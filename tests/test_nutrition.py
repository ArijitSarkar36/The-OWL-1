"""Unit tests for Decimal-safe nutrition calculations (PRD Section 12 & Goal G2)."""

from decimal import Decimal

from app.utils.nutrition import (
    calculate_item_nutrition,
    calculate_target_percentages,
    format_nutrition,
    sum_nutrition,
)


def test_prd_worked_example_150g_of_10g_protein():
    """Test case T-06: 150 g of food with 10 g protein/100g yields 15.0 g protein."""
    food = {
        "calories_per_100g": Decimal("200.00"),
        "protein_per_100g": Decimal("10.00"),
        "carbs_per_100g": Decimal("30.00"),
        "fat_per_100g": Decimal("4.00"),
    }
    raw = calculate_item_nutrition(Decimal("150"), food)
    formatted = format_nutrition(raw)

    assert formatted["calories"] == Decimal("300")
    assert formatted["protein"] == Decimal("15.0")
    assert formatted["carbs"] == Decimal("45.0")
    assert formatted["fat"] == Decimal("6.0")


def test_multi_food_meal_sums_without_intermediate_rounding():
    """Test case T-07: Multiple items are summed unrounded, then rounded once for display."""
    rice = {
        "calories_per_100g": Decimal("130.00"),
        "protein_per_100g": Decimal("2.69"),
        "carbs_per_100g": Decimal("28.17"),
        "fat_per_100g": Decimal("0.28"),
    }
    chicken = {
        "calories_per_100g": Decimal("165.00"),
        "protein_per_100g": Decimal("31.02"),
        "carbs_per_100g": Decimal("0.00"),
        "fat_per_100g": Decimal("3.57"),
    }
    # 150g rice + 120g chicken:
    # Calories: 1.5*130 + 1.2*165 = 195 + 198 = 393
    # Protein: 1.5*2.69 + 1.2*31.02 = 4.035 + 37.224 = 41.259 -> 41.3
    # Carbs: 1.5*28.17 + 0 = 42.255 -> 42.3
    # Fat: 1.5*0.28 + 1.2*3.57 = 0.42 + 4.284 = 4.704 -> 4.7
    item_1 = calculate_item_nutrition("150", rice)
    item_2 = calculate_item_nutrition("120", chicken)
    totals = format_nutrition(sum_nutrition([item_1, item_2]))

    assert totals["calories"] == Decimal("393")
    assert totals["protein"] == Decimal("41.3")
    assert totals["carbs"] == Decimal("42.3")
    assert totals["fat"] == Decimal("4.7")


def test_egg_and_oats_breakfast_case():
    """Known case: 100g boiled egg + 50g dry rolled oats + 250g whole milk."""
    egg = {
        "calories_per_100g": Decimal("155.00"),
        "protein_per_100g": Decimal("12.58"),
        "carbs_per_100g": Decimal("1.12"),
        "fat_per_100g": Decimal("10.61"),
    }
    oats = {
        "calories_per_100g": Decimal("379.00"),
        "protein_per_100g": Decimal("13.50"),
        "carbs_per_100g": Decimal("68.70"),
        "fat_per_100g": Decimal("5.89"),
    }
    milk = {
        "calories_per_100g": Decimal("61.00"),
        "protein_per_100g": Decimal("3.27"),
        "carbs_per_100g": Decimal("4.63"),
        "fat_per_100g": Decimal("3.20"),
    }
    # Calories: 155 + 189.5 + 152.5 = 497.0 -> 497
    # Protein: 12.58 + 6.75 + 8.175 = 27.505 -> 27.5
    # Carbs: 1.12 + 34.35 + 11.575 = 47.045 -> 47.0
    # Fat: 10.61 + 2.945 + 8.00 = 21.555 -> 21.6
    totals = format_nutrition(
        sum_nutrition(
            [
                calculate_item_nutrition(100, egg),
                calculate_item_nutrition(50, oats),
                calculate_item_nutrition(250, milk),
            ]
        )
    )
    assert totals["calories"] == Decimal("497")
    assert totals["protein"] == Decimal("27.5")
    assert totals["carbs"] == Decimal("47.0")
    assert totals["fat"] == Decimal("21.6")


def test_small_oil_and_peanut_butter_precision():
    """Known case: 14g olive oil + 16g peanut butter."""
    oil = {
        "calories_per_100g": Decimal("884.00"),
        "protein_per_100g": Decimal("0.00"),
        "carbs_per_100g": Decimal("0.00"),
        "fat_per_100g": Decimal("100.00"),
    }
    pb = {
        "calories_per_100g": Decimal("588.00"),
        "protein_per_100g": Decimal("21.90"),
        "carbs_per_100g": Decimal("24.00"),
        "fat_per_100g": Decimal("49.50"),
    }
    # Calories: 0.14*884 + 0.16*588 = 123.76 + 94.08 = 217.84 -> 218
    # Protein: 0.16*21.90 = 3.504 -> 3.5
    # Carbs: 0.16*24.00 = 3.84 -> 3.8
    # Fat: 14.0 + 7.92 = 21.92 -> 21.9
    totals = format_nutrition(
        sum_nutrition(
            [
                calculate_item_nutrition("14", oil),
                calculate_item_nutrition("16", pb),
            ]
        )
    )
    assert totals["calories"] == Decimal("218")
    assert totals["protein"] == Decimal("3.5")
    assert totals["carbs"] == Decimal("3.8")
    assert totals["fat"] == Decimal("21.9")


def test_empty_totals_and_target_percentages_clamped():
    """Zero totals yield zeros and exceeding targets clamp cleanly at 100%."""
    empty = format_nutrition(sum_nutrition([]))
    assert empty == {
        "calories": Decimal("0"),
        "protein": Decimal("0.0"),
        "carbs": Decimal("0.0"),
        "fat": Decimal("0.0"),
    }

    pcts = calculate_target_percentages(
        {
            "calories": Decimal("2500"),
            "protein": Decimal("50.0"),
            "carbs": Decimal("0.0"),
            "fat": Decimal("65.0"),
        },
        {"calories": 2000, "protein": 100, "carbs": 250, "fat": 65},
    )
    assert pcts == {"calories": 100, "protein": 50, "carbs": 0, "fat": 100}

