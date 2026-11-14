# Fitness & Nutrition Tracking Web Application

A server-rendered BCA Minor Project built with **Python 3 / Flask**, **MySQL (WAMP / phpMyAdmin)**, **HTML5 / Tailwind CSS**, and **Vanilla JavaScript**, styled in an **Industrial Neomorphism** instrument chassis theme.

> **Disclaimer:** This application records user-entered meals and workouts for personal tracking only. It does not diagnose medical conditions, prescribe diets, or replace professional medical or nutritional advice.

---

## 1. Architecture & Request Flow

The codebase follows a clean 3-layer separation (`routes -> services -> db`):

1. **Browser (HTML5 + Tailwind CSS + Vanilla JS)** renders semantic forms and dynamic meal rows (`meals.js`), workout type toggling (`workouts.js`), and client-side hints (`validation.js`, `nav.js`).
2. **Flask Blueprints (`app/routes/`)** verify session authentication (`@login_required`), validate CSRF tokens, check user ownership on every record, and re-validate all inputs on the server (`app/utils/validators.py`).
3. **Services & Utilities (`app/services/`, `app/utils/nutrition.py`)** run parameterized `%s` SQL queries through `app/db.py` (`mysql-connector-python`), wrap multi-table meal writes in single database transactions, and compute nutrition totals with Python `decimal.Decimal` (rounding only at display: `0` decimals for calories, `1` decimal for protein, carbs, and fat).
4. **MySQL 8.0.16+** enforces relational integrity across **exactly 5 tables**: `users`, `foods`, `meals`, `meal_items`, and `workouts`.

---

## 2. Database Schema & Deletion Rules

Defined in [database/schema.sql](database/schema.sql):

- **`users`**: `user_id` (PK), `full_name`, `email` (UNIQUE), `password_hash` (salted Werkzeug hash), optional `height_cm` (cm), optional `weight_kg` (kg), `created_at`.
- **`foods`**: Shared read-only catalogue (`food_id` PK, `food_name` UNIQUE, `calories_per_100g`, `protein_per_100g`, `carbs_per_100g`, `fat_per_100g`).
- **`meals`**: `meal_id` (PK), `user_id` (FK -> `users.user_id` `ON DELETE CASCADE`), `meal_date`, `meal_type` (`breakfast`, `lunch`, `dinner`, `snack`), `created_at`.
- **`meal_items`**: Composite PK `(meal_id, food_id)`, `quantity_g` (`CHECK > 0 AND <= 10000`).
  - `meal_id` -> `meals.meal_id` uses `ON DELETE CASCADE` (deleting a meal deletes its items).
  - `food_id` -> `foods.food_id` uses `ON DELETE RESTRICT` (foods referenced in meals cannot be deleted).
- **`workouts`**: `workout_id` (PK), `user_id` (FK -> `users.user_id` `ON DELETE CASCADE`), `workout_date`, `workout_type` (stored directly—no separate `workout_type` table), `exercise_name`, optional `sets`, `reps`, `weight_kg`, required `duration_minutes` (`1..1440`), optional `notes`.

---

## 3. Food Seed Sources

Defined in [database/seed_foods.sql](database/seed_foods.sql) (42 common foods, values per 100 g, cooked and raw separated):

- **USDA FoodData Central (`fdc.nal.usda.gov`)**: White rice (cooked & raw), brown rice (cooked), whole-wheat roti/chapati, whole-wheat & white bread, rolled oats (dry & cooked), chickpeas (boiled), red kidney beans (boiled), whole egg (hard-boiled & raw), chicken breast (cooked), Atlantic salmon (cooked), firm tofu, whole & nonfat milk, nonfat Greek yogurt, cheddar cheese, banana, apple, orange, avocado, potato (boiled & raw), sweet potato (boiled), spinach, broccoli, tomato, carrot, raw peanuts, smooth peanut butter, raw almonds, olive oil, salted butter, honey.
- **IFCT 2017 (ICMR-NIN)**: Toor dal (dry/raw & cooked), moong dal (dry/raw & cooked), paneer, whole-milk curd/plain yogurt.

---

## 4. Local Setup Instructions (Windows + WAMP + Python)

1. **Install Python 3.10+** (if not already installed) and check `python --version`.
2. **Start WAMP Server** and confirm the MySQL service (`wampmysqld64`, MySQL 8.0.16+) is running.
3. **Create and seed the database** using phpMyAdmin or the MySQL CLI:
   - Import `database/schema.sql`
   - Import `database/seed_foods.sql`
4. **Create a virtual environment & install dependencies** in the project root:
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
5. **Configure environment variables**:
   - Copy `.env.example` to `.env`.
   - Set a strong `SECRET_KEY` and your MySQL credentials (`DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`).
6. **Run the Flask development server**:
   ```powershell
   flask --app run run --debug
   ```
   Open `http://127.0.0.1:5000` in your browser.

---

## 5. Running Automated Tests

```powershell
pytest -v
```

Covers:
- `tests/test_nutrition.py`: `Decimal` nutrition formula `(quantity_g / 100) * nutrient_per_100g`, unrounded summing, display rounding.
- `tests/test_validators.py`: registration validation, quantity bounds, duplicate food rejection, future-date rejection, workout preset and custom `"Other"` type validation.
- `tests/test_app_routes.py`: schema 5-table check, unauthenticated redirects, CSRF verification, user isolation `404` checks, and new-user empty-state dashboard rendering.

