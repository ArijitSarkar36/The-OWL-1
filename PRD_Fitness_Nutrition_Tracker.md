# Product Requirements Document
## Fitness and Nutrition Tracking Web Application
**Project type:** BCA Minor Project | **Version:** 1.0 (Draft for review) | **Status:** Awaiting approval before implementation

---

## 1. Executive Summary

This project is a server-rendered web application where individual users can register, log meals made up of multiple foods, see automatically calculated calories and macronutrients, log workouts, and review their history on a dashboard.

The stack is fixed by the brief: **Flask (Python) + MySQL + HTML/Tailwind CSS + vanilla JavaScript**. The database contains exactly **five entities**: USER, MEAL, FOOD, MEAL_ITEM, WORKOUT.

The MVP prioritises: (1) database correctness, (2) security fundamentals, (3) working CRUD with real data, (4) ease of explanation during evaluation. It deliberately excludes AI features, photo uploads, social features and mobile apps.

---

## 2. Problem Statement and Proposed Solution

**Problem.** Fitness-minded people track meals, nutrients and workouts across notebooks, spreadsheets and separate apps, which makes consistent tracking and review difficult.

**Solution.** One web application that:
- stores foods with nutrition values per 100 g,
- calculates nutrition from the quantity eaten,
- keeps a per-user meal diary and workout log in a relational database,
- shows today's totals and recent history on a dashboard.

The application is a tracking tool only. It does not diagnose, prescribe diets, or replace professional advice (a visible disclaimer is included in the footer).

---

## 3. Goals and Measurable Success Criteria

| # | Goal | Success measure |
|---|------|-----------------|
| G1 | Secure individual accounts | Registration, login, logout work; passwords stored only as hashes; 100% of private routes reject unauthenticated access |
| G2 | Accurate nutrition tracking | Calculated totals match hand-calculated values for at least 5 known test cases (zero tolerance beyond rounding to 1 decimal) |
| G3 | Complete CRUD for meals and workouts | Create/read/update/delete works for both, verified by the test plan |
| G4 | Data isolation | A user can never read, edit or delete another user's records (tested via direct URL manipulation) |
| G5 | Correct relational design | Exactly 5 tables, foreign keys enforced, deletion rules documented and tested |
| G6 | Usable UI | All 8 required pages usable at 360 px (mobile) and 1280 px (desktop) widths |
| G7 | Explainable | Student can explain the ER diagram, nutrition formula and request flow in a 10-minute demo |

---

## 4. Target Users and Personas

**Primary users:** general fitness enthusiasts, students and beginners wanting simple record keeping.

**Persona 1 – Aarav, 20, college student.** Starting to go to the gym. Wants to know roughly how much protein he eats per day and whether he trained this week. Low tolerance for complicated apps.

**Persona 2 – Meera, 27, working professional.** Does cardio and calisthenics. Wants a quick way to log lunch and see her calorie total for the day.

**Persona 3 – Evaluator/Examiner (secondary).** Wants to see a clear schema, working CRUD, secure authentication and correct calculations.

---

## 5. Functional Requirements

Priority key: **M** = Must have, **S** = Should have, **C** = Could have.

### 5.1 Authentication and Sessions
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-A1 | Registration page with name, email, password (and confirm password) | M |
| FR-A2 | Server-side validation of required fields and email format | M |
| FR-A3 | Reject duplicate email (enforced by UNIQUE constraint and a friendly check) | M |
| FR-A4 | Store only password hashes | M |
| FR-A5 | Login verifies credentials on the server and creates a session | M |
| FR-A6 | Logout clears the session | M |
| FR-A7 | Protected routes redirect unauthenticated users to login | M |
| FR-A8 | Every private record query is filtered by the logged-in `user_id` | M |
| FR-A9 | Generic login error ("Invalid email or password") to avoid revealing which was wrong | M |
| FR-A10 | CSRF protection on all state-changing forms | S |
| FR-A11 | Basic login rate limiting | C |

### 5.2 Food Catalogue
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-F1 | Food table seeded with a small curated dataset (about 30–50 common foods) | M |
| FR-F2 | All values stored per 100 g | M |
| FR-F3 | Food catalogue page listing foods with nutrition values | M |
| FR-F4 | Search foods by name (server-side `LIKE` query, parameterised) | M |
| FR-F5 | Food selection with search/filter inside the meal form | M |
| FR-F6 | No fabricated values: every seeded value must come from a cited source (see Section 12.4) | M |

> Foods that are naturally measured in other units (e.g. eggs, milk in ml) are handled by recording them in grams (see Unresolved Decision U3).

### 5.3 Meal Logging
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-M1 | Create a meal with date and category (breakfast, lunch, dinner, snack) | M |
| FR-M2 | Add one or more foods with quantity in grams | M |
| FR-M3 | Display live calculated nutrition on the form (JavaScript preview) | S |
| FR-M4 | Server recalculates and never trusts client-calculated totals | M |
| FR-M5 | Save meal and meal items in a single database transaction | M |
| FR-M6 | Meal history list (newest first) with per-meal totals | M |
| FR-M7 | Edit meal date, category, foods and quantities | M |
| FR-M8 | Delete a meal (with confirmation); its items are deleted with it | M |
| FR-M9 | Filter meal history by date | S |
| FR-M10 | Pagination of history | C |

### 5.4 Daily Nutrition Summary
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-D1 | Show total calories, protein, carbs, fat for a selected date | M |
| FR-D2 | Totals computed at query time from MEAL and MEAL_ITEM (no stored totals) | M |
| FR-D3 | Date picker to view previous days | M |
| FR-D4 | Summary reflects adds, edits and deletes automatically | M |
| FR-D5 | Optional daily targets shown as defaults | C (see U4) |

### 5.5 Workout Tracking
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-W1 | Add workout: date, type, duration (minutes), optional notes | M |
| FR-W2 | Type stored in the `workout_type` column of WORKOUT | M |
| FR-W3 | Type selection from preset list (Upper Body, Lower Body, Full Body, Calisthenics, Armwrestling, Cardio, Other) | M |
| FR-W4 | Workout history list (newest first) | M |
| FR-W5 | Edit and delete workouts | M |
| FR-W6 | Simple summary: workouts and total minutes in the last 7 days | S |
| FR-W7 | Simple bar chart of weekly activity (plain HTML/CSS bars, no chart library) | C |

### 5.6 Dashboard
| ID | Requirement | Priority |
|----|-------------|----------|
| FR-H1 | Today's calories, protein, carbs, fat from the database | M |
| FR-H2 | Meals recorded today | M |
| FR-H3 | Workouts recorded today | M |
| FR-H4 | Recent meals (last 5) and recent workouts (last 5) | M |
| FR-H5 | Empty state with call-to-action buttons for new users | M |
| FR-H6 | 7-day calorie history summary (table or CSS bars) | S |

### 5.7 Scope Classification Summary

| Category | Items |
|----------|-------|
| **Must have** | Auth, user data isolation, food catalogue (read), meal CRUD with multi-food items, nutrition calculation, daily summary, workout CRUD, dashboard with real data, validation, responsive UI, SQL script, docs |
| **Should have** | CSRF protection, live nutrition preview, meal date filter, 7-day workout summary, 7-day calorie history, flash messages and confirmation dialogs |
| **Could have** | Rate limiting, pagination, simple CSS bar charts, optional daily target defaults, password change page |
| **Out of scope** | See Section 6 |

---

## 6. Out of Scope (Not to be built without approval)

Photo uploads or camera integration; image recognition; AI food identification or nutrition estimation from photos; Android/iOS apps; social features, messaging, community; public profiles; payments or subscriptions; AI fitness coaching; workout planning or exercise prescription; wearable integration; medical advice; admin dashboards or multiple roles; React, Node.js or any additional frontend framework; any sixth database table.

---

## 7. Non-Functional Requirements

| Area | Requirement |
|------|-------------|
| Performance | Pages load in under 2 seconds on a local machine with up to 1,000 records per user |
| Security | Section 13 |
| Usability | Consistent navigation; clear validation messages; confirmation before deletes |
| Responsiveness | Works from 360 px to desktop widths |
| Accessibility | Every input has a `<label>`; keyboard-navigable; sufficient colour contrast; visible focus states |
| Maintainability | Simple folder structure; comments on key logic; no unnecessary dependencies |
| Portability | Runs on Windows, macOS or Linux with Python 3.10+ and MySQL 8.0.16+ |
| Data integrity | Foreign keys, CHECK constraints, transactions for multi-table writes |
| Reliability | Database errors show a friendly message; details only go to server logs |

---

## 8. User Stories with Acceptance Criteria

**US-1 Register.** As a new user, I want to create an account so my data is private.
- Valid name/email/password creates an account and redirects to login.
- Email already registered shows an error and creates nothing.
- Invalid email format or short password (under 8 characters) is rejected by the server.
- Database row contains a hash, not the password.

**US-2 Login/Logout.** As a user, I want to log in and out securely.
- Correct credentials create a session and open the dashboard.
- Wrong credentials show a generic error and no session exists.
- After logout, pressing Back and visiting a protected URL redirects to login.

**US-3 Browse foods.** As a user, I want to search foods and view their nutrition.
- Searching "rice" lists matching foods.
- Each food shows values per 100 g with units labelled.

**US-4 Log a meal.** As a user, I want to log a meal with several foods.
- I can choose date, category and at least one food with a quantity greater than 0.
- Saving stores one MEAL row and one MEAL_ITEM row per food.
- Totals shown match the formula in Section 12.
- A meal with zero foods is rejected.

**US-5 Edit/delete a meal.** As a user, I want to correct mistakes.
- Editing quantities updates the meal total and the daily summary.
- Deleting removes the meal and its items; daily summary decreases accordingly.
- Attempting to edit another user's meal ID returns 404 (or 403).

**US-6 Daily summary.** As a user, I want to see totals for any day.
- Selecting a date shows calories, protein, carbs, fat for that date only.
- A day with no meals shows zeros and an empty-state message.

**US-7 Log a workout.** As a user, I want to record workouts.
- Date, type and duration (whole number > 0) are required; notes are optional.
- The type is saved in `workout.workout_type`.

**US-8 Edit/delete a workout.** As a user, I can modify or remove my workouts; other users' workouts are inaccessible.

**US-9 Dashboard.** As a user, I want a quick overview.
- Shows today's totals, today's meals and workouts, recent history.
- New users see a helpful empty state, not fake numbers.

**US-10 Mobile use.** As a user, I can use all pages on a phone browser without horizontal scrolling.

---

## 9. Main User Journeys

**Journey 1: First use.** Register → Login → Dashboard (empty state) → "Add your first meal" → select foods → Save → Dashboard now shows totals.

**Journey 2: Daily logging.** Login → Add Meal → pick category → search and add foods with grams → review live totals → Save → Meal History.

**Journey 3: Correcting an entry.** Meal History → Edit → change quantity → Save → Dashboard/daily summary updated.

**Journey 4: Workout logging.** Login → Add Workout → type, date, duration, notes → Save → Workout History.

**Journey 5: Review past day.** Dashboard or Meal History → choose date → view that day's totals and meals.

**Request flow (for demonstration):** Browser → Flask route → session/auth check → validation → parameterised SQL via the DB layer → MySQL → data returned → Jinja2 template renders HTML → browser.

---

## 10. Page-by-Page UI Requirements

Shared layout (`base.html`): top navigation (Dashboard, Foods, Meals, Workouts, Logout), flash-message area, footer with disclaimer. On mobile the nav collapses into a toggle menu (small vanilla JS).

| # | Page | Key contents | States |
|---|------|--------------|--------|
| 1 | **Register** | Name, email, password, confirm password; link to login | Field errors, duplicate email error |
| 2 | **Login** | Email, password; link to register | Generic error message |
| 3 | **Dashboard** | Today's calorie/protein/carb/fat cards; today's meals and workouts; recent 5 meals and workouts; quick-action buttons; optional 7-day summary | Empty state for new users |
| 4 | **Food Catalogue** | Search box; table/cards (name, kcal, P, C, F per 100 g) | No-results state |
| 5 | **Add/Edit Meal** | Date, category select, dynamic food rows (food select + grams), add/remove row, live totals preview, Save/Cancel | Validation errors; success flash |
| 6 | **Meal History** | Date filter; list of meals grouped by date with category, foods and totals; Edit/Delete actions; daily total per date | Empty state; delete confirmation |
| 7 | **Add/Edit Workout** | Date, type select (custom text field shown for "Other"), duration, notes | Validation errors |
| 8 | **Workout History** | List with date, type, duration, notes; Edit/Delete; 7-day summary | Empty state |

Design rules: Tailwind utility classes; neutral palette with one accent colour; readable type; cards or tables per page; no heavy animation or gradients.

---

## 11. Database Design

### 11.1 Entities and Attributes

**USER** (table name `users`, since `USER` is a reserved word in some SQL contexts)
| Column | Type | Constraints |
|--------|------|-------------|
| user_id | INT UNSIGNED | PK, AUTO_INCREMENT |
| name | VARCHAR(100) | NOT NULL |
| email | VARCHAR(255) | NOT NULL, UNIQUE |
| password_hash | VARCHAR(255) | NOT NULL |

**MEAL**
| Column | Type | Constraints |
|--------|------|-------------|
| meal_id | INT UNSIGNED | PK, AUTO_INCREMENT |
| user_id | INT UNSIGNED | NOT NULL, FK → users.user_id, ON DELETE CASCADE |
| meal_date | DATE | NOT NULL |
| meal_type | ENUM('breakfast','lunch','dinner','snack') | NOT NULL |

Index: `(user_id, meal_date)`.

**FOOD**
| Column | Type | Constraints |
|--------|------|-------------|
| food_id | INT UNSIGNED | PK, AUTO_INCREMENT |
| food_name | VARCHAR(150) | NOT NULL, UNIQUE |
| calories_per_100g | DECIMAL(7,2) | NOT NULL, CHECK ≥ 0 |
| protein_per_100g | DECIMAL(6,2) | NOT NULL, CHECK ≥ 0 |
| carbs_per_100g | DECIMAL(6,2) | NOT NULL, CHECK ≥ 0 |
| fat_per_100g | DECIMAL(6,2) | NOT NULL, CHECK ≥ 0 |

**MEAL_ITEM**
| Column | Type | Constraints |
|--------|------|-------------|
| meal_id | INT UNSIGNED | FK → meal.meal_id, ON DELETE CASCADE |
| food_id | INT UNSIGNED | FK → food.food_id, ON DELETE RESTRICT |
| quantity_grams | DECIMAL(7,2) | NOT NULL, CHECK > 0 (and ≤ 10000) |

Primary key: composite **(meal_id, food_id)**. Index on `food_id` (needed for the FK).

**WORKOUT**
| Column | Type | Constraints |
|--------|------|-------------|
| workout_id | INT UNSIGNED | PK, AUTO_INCREMENT |
| user_id | INT UNSIGNED | NOT NULL, FK → users.user_id, ON DELETE CASCADE |
| workout_date | DATE | NOT NULL |
| workout_type | VARCHAR(50) | NOT NULL |
| duration_minutes | SMALLINT UNSIGNED | NOT NULL, CHECK > 0 |
| notes | TEXT | NULL |

Index: `(user_id, workout_date)`. No separate workout-type table.

### 11.2 Relationships

- USER 1 — N MEAL
- USER 1 — N WORKOUT
- MEAL 1 — N MEAL_ITEM
- FOOD 1 — N MEAL_ITEM
- MEAL N — M FOOD, resolved by MEAL_ITEM

### 11.3 ER Diagram (Mermaid)

```mermaid
erDiagram
    USERS ||--o{ MEAL : "has"
    USERS ||--o{ WORKOUT : "logs"
    MEAL ||--|{ MEAL_ITEM : "contains"
    FOOD ||--o{ MEAL_ITEM : "appears in"

    USERS {
        int user_id PK
        varchar name
        varchar email UK
        varchar password_hash
    }
    MEAL {
        int meal_id PK
        int user_id FK
        date meal_date
        enum meal_type
    }
    FOOD {
        int food_id PK
        varchar food_name UK
        decimal calories_per_100g
        decimal protein_per_100g
        decimal carbs_per_100g
        decimal fat_per_100g
    }
    MEAL_ITEM {
        int meal_id PK,FK
        int food_id PK,FK
        decimal quantity_grams
    }
    WORKOUT {
        int workout_id PK
        int user_id FK
        date workout_date
        varchar workout_type
        smallint duration_minutes
        text notes
    }
```

### 11.4 Deletion Rules

| Action | Behaviour | Reason |
|--------|-----------|--------|
| Delete a MEAL | Its MEAL_ITEM rows are deleted (CASCADE) | Items have no meaning without the meal |
| Delete a USER (not exposed in UI) | Their meals, meal items and workouts cascade | Keeps no orphans; supports testing |
| Delete a FOOD | Blocked if used in any meal (RESTRICT) | Preserves historical nutrition accuracy |
| Delete a WORKOUT | Row deleted | No dependants |

### 11.5 Reference Schema Script (to be finalised during implementation)

```sql
CREATE DATABASE IF NOT EXISTS fitness_tracker
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE fitness_tracker;

CREATE TABLE users (
  user_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  email VARCHAR(255) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE food (
  food_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  food_name VARCHAR(150) NOT NULL UNIQUE,
  calories_per_100g DECIMAL(7,2) NOT NULL CHECK (calories_per_100g >= 0),
  protein_per_100g  DECIMAL(6,2) NOT NULL CHECK (protein_per_100g  >= 0),
  carbs_per_100g    DECIMAL(6,2) NOT NULL CHECK (carbs_per_100g    >= 0),
  fat_per_100g      DECIMAL(6,2) NOT NULL CHECK (fat_per_100g      >= 0)
) ENGINE=InnoDB;

CREATE TABLE meal (
  meal_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  user_id INT UNSIGNED NOT NULL,
  meal_date DATE NOT NULL,
  meal_type ENUM('breakfast','lunch','dinner','snack') NOT NULL,
  FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
  INDEX idx_meal_user_date (user_id, meal_date)
) ENGINE=InnoDB;

CREATE TABLE meal_item (
  meal_id INT UNSIGNED NOT NULL,
  food_id INT UNSIGNED NOT NULL,
  quantity_grams DECIMAL(7,2) NOT NULL CHECK (quantity_grams > 0),
  PRIMARY KEY (meal_id, food_id),
  FOREIGN KEY (meal_id) REFERENCES meal(meal_id) ON DELETE CASCADE,
  FOREIGN KEY (food_id) REFERENCES food(food_id) ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE workout (
  workout_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  user_id INT UNSIGNED NOT NULL,
  workout_date DATE NOT NULL,
  workout_type VARCHAR(50) NOT NULL,
  duration_minutes SMALLINT UNSIGNED NOT NULL CHECK (duration_minutes > 0),
  notes TEXT NULL,
  FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
  INDEX idx_workout_user_date (user_id, workout_date)
) ENGINE=InnoDB;
```

---

## 12. Nutrition Calculation Logic

### 12.1 Formula
For each food item and each nutrient (calories, protein, carbs, fat):

```
contribution = (quantity_grams / 100) × nutrient_per_100g
```

Meal total = sum of contributions of its items.
Daily total = sum of contributions across all of the user's meals with that `meal_date`.

**Worked example:** Food has 10 g protein per 100 g; user eats 150 g → (150 / 100) × 10 = **15 g protein**.

### 12.2 Reference SQL for a daily total

```sql
SELECT
  COALESCE(SUM(mi.quantity_grams / 100 * f.calories_per_100g), 0) AS calories,
  COALESCE(SUM(mi.quantity_grams / 100 * f.protein_per_100g), 0)  AS protein,
  COALESCE(SUM(mi.quantity_grams / 100 * f.carbs_per_100g), 0)    AS carbs,
  COALESCE(SUM(mi.quantity_grams / 100 * f.fat_per_100g), 0)      AS fat
FROM meal m
JOIN meal_item mi ON mi.meal_id = m.meal_id
JOIN food f       ON f.food_id = mi.food_id
WHERE m.user_id = %s AND m.meal_date = %s;
```

### 12.3 Precision and Rounding
- Store values as DECIMAL; use Python `Decimal` (not float) for calculation.
- Do not round intermediate values; round only for display (calories to 0 decimals, macros to 1 decimal).
- Zero, negative, non-numeric and unreasonably large quantities are rejected by the server.

### 12.4 Sample Food Dataset
A seed file of roughly 30–50 common foods (e.g. cooked rice, roti/chapati, dal, paneer, egg, chicken breast, milk, curd, banana, apple, oats, peanuts, potato, bread) will be created. **Every value must be copied from a documented source** such as the Indian Food Composition Tables (IFCT 2017) or the USDA FoodData Central, with the source noted per row or in a README table. The PRD does not supply numbers, to avoid inventing unreliable values. Cooked and raw versions of a food must be separate entries.

---

## 13. Security and Data Privacy Requirements

| Requirement | Implementation |
|-------------|----------------|
| Password hashing | `werkzeug.security.generate_password_hash` / `check_password_hash` (or bcrypt) |
| SQL injection | Parameterised queries only (`%s` placeholders); no string-built SQL |
| Authentication on the server | Flask session with a `login_required` decorator |
| Ownership checks | Every query on MEAL/WORKOUT includes `AND user_id = <session user>`; foreign IDs return 404 |
| Server-side validation | All inputs re-validated in Python regardless of JavaScript |
| Secrets | `SECRET_KEY`, DB host/user/password in `.env` (excluded by `.gitignore`); `.env.example` supplied |
| Session settings | `HttpOnly`, `SameSite=Lax`; `Secure` flag enabled when deployed over HTTPS; session regenerated at login |
| Error handling | Custom 404/500 pages; DB exceptions logged server-side, friendly message shown to user |
| Logging | Never log passwords, hashes or session secrets |
| XSS | Rely on Jinja2 auto-escaping; never use `|safe` on user content |
| CSRF (Should) | Flask-WTF `CSRFProtect` or a hand-rolled token |
| Privacy | Only name, email and activity data are stored; no data is shared with third parties |

---

## 14. Error Handling and Validation Rules

| Field | Rule |
|-------|------|
| Name | Required, 1–100 characters (trimmed) |
| Email | Required, valid format, max 255, stored lower-case, unique |
| Password | Required, minimum 8 characters; confirmation must match |
| Meal date | Required, valid date; future dates rejected (or limited to today) — see U5 |
| Meal type | Must be one of the four allowed values |
| Meal items | At least one; each food must exist; no duplicate food in the same meal |
| Quantity (g) | Numeric, greater than 0, maximum 10,000 |
| Workout date | Required, valid date |
| Workout type | Required; from preset list; for "Other", a custom text of up to 50 characters |
| Duration | Whole number between 1 and 1,440 |
| Notes | Optional, maximum 1,000 characters |

Error behaviour: validation errors re-render the form with the entered values preserved and a message next to each field; success actions show a flash message; unexpected errors show a generic page and are logged.

---

## 15. Architecture and Technology Choices

### 15.1 Technology Stack
| Layer | Choice | Notes |
|-------|--------|-------|
| Frontend | HTML5 + Jinja2 templates, Tailwind CSS, vanilla JS | Server-rendered |
| Backend | Python 3.10+, Flask | Blueprints (auth, meals, workouts, foods, dashboard) |
| Database | MySQL 8.0.16+ | CHECK constraints are only enforced from 8.0.16 |
| DB access | `mysql-connector-python` with parameterised queries | Plain SQL is easier to explain than an ORM for a DBMS-focused project |
| Config | `python-dotenv` and `.env` | |

### 15.2 Tailwind CSS Setup (decision)
- **CDN (`cdn.tailwindcss.com`)** is simple but is intended for development only: it compiles in the browser, adds load time, needs internet access, and is not recommended for production.
- **Recommended:** the **Tailwind standalone CLI**, which builds a static `output.css` and requires **no Node.js installation**, so it respects the "no Node.js" constraint. The compiled CSS is committed so the app runs without the CLI.
- **Fallback:** use the CDN during development and switch to the compiled build before final submission.

### 15.3 Proposed Folder Structure
```
fitness-tracker/
├── app.py                  # entry point, app factory
├── config.py               # loads environment variables
├── db.py                   # connection helper
├── auth.py                 # register, login, logout, login_required
├── meals.py                # meal routes
├── workouts.py             # workout routes
├── foods.py                # food catalogue routes
├── dashboard.py            # dashboard route
├── utils/validators.py     # validation helpers
├── utils/nutrition.py      # calculation helpers
├── templates/              # base.html and the 8 page templates (+ error pages)
├── static/
│   ├── css/ (input.css, output.css)
│   └── js/ (meal_form.js, validation.js, nav.js)
├── sql/ (schema.sql, seed_foods.sql)
├── tests/                  # test scripts
├── .env.example
├── requirements.txt
└── README.md
```

### 15.4 Main Routes (indicative)
`/register`, `/login`, `/logout`, `/dashboard`, `/foods`, `/meals`, `/meals/new`, `/meals/<id>/edit`, `/meals/<id>/delete` (POST), `/workouts`, `/workouts/new`, `/workouts/<id>/edit`, `/workouts/<id>/delete` (POST). Deletes are POST requests, never GET links.

### 15.5 Architecture Overview
Browser ↔ Flask (routing, session, validation, business logic) ↔ MySQL. JavaScript is limited to form validation hints, adding/removing meal rows, live preview of totals, mobile menu toggle, and delete confirmation.

---

## 16. Testing Strategy

1. **Manual functional testing** against a test-case table (ID, steps, expected result, actual result, pass/fail).
2. **Automated tests (Should)**: `pytest` for the nutrition calculation and validators; optional Flask test-client tests for auth and ownership.
3. **Database tests**: attempt to insert invalid FK, negative quantity, duplicate email; verify cascade and restrict behaviour.
4. **Security tests**: access protected URLs when logged out; access another user's record ID; SQL-injection strings in search/login fields; check that DB contains hashes.
5. **UI tests**: Chrome and Firefox; viewport widths 360 px, 768 px, 1280 px; keyboard-only navigation of forms.

**Sample test cases**

| ID | Scenario | Expected |
|----|----------|----------|
| T-01 | Register with new email | Account created |
| T-02 | Register with an existing email | Rejected |
| T-03 | Login with wrong password | No session; generic error |
| T-04 | Open `/dashboard` logged out | Redirect to login |
| T-05 | User B opens `/meals/<A's id>/edit` | 404/403 |
| T-06 | 150 g of food with 10 g protein/100 g | 15.0 g protein |
| T-07 | Meal with two foods | Totals equal the sum |
| T-08 | Quantity 0, −5 or "abc" | Rejected with message |
| T-09 | Edit quantity then check dashboard | Totals updated |
| T-10 | Delete meal | Meal and meal_items rows gone |
| T-11 | Delete a food that is used in a meal | Blocked |
| T-12 | Workout type saved | `workout.workout_type` has the value |
| T-13 | New user dashboard | Empty state, no fake data |
| T-14 | Schema inspection | 5 tables, no image columns, no workout_type table |

---

## 17. Development Milestones and Priorities

| Phase | Work | Priority |
|-------|------|----------|
| 1. Setup | Environment, folder structure, DB creation, `.env`, Tailwind build | M |
| 2. Database | Final schema script, seed foods with sources | M |
| 3. Authentication | Register, login, logout, `login_required`, base layout | M |
| 4. Food catalogue | List and search | M |
| 5. Meal logging | Create, list, edit, delete; nutrition calculation | M |
| 6. Workouts | CRUD and history | M |
| 7. Dashboard and daily summary | Real data and empty states | M |
| 8. Polish | Validation messages, responsive fixes, error pages, CSRF, charts if time | S/C |
| 9. Testing | Execute test plan, fix defects, record results | M |
| 10. Documentation | README, ER diagram, demo explanation, final report | M |

Suggested rule: Phases 1–7 must be fully working before any Should/Could item is started.

---

## 18. Risks, Assumptions, and Unresolved Decisions

### 18.1 Risks
| Risk | Mitigation |
|------|------------|
| Incorrect or unreliable nutrition data | Cite sources; keep dataset small; verify values |
| Scope creep from AI-generated suggestions | Follow Section 6; every new feature needs approval |
| AI-generated code not understood by the student | Build in small phases; comment code; rehearse the explanation |
| Authorisation bugs (users seeing others' data) | Central ownership-check helper; explicit tests |
| MySQL version lacking CHECK enforcement | Require 8.0.16+; also validate in Python |
| Tailwind CDN not acceptable for evaluation | Use the standalone CLI build |

### 18.2 Assumptions
- Single-user-per-account usage on a local machine; deployment is optional.
- Users enter quantities in grams.
- Dates are plain calendar dates; time of day and time zones are not tracked.
- English interface only.
- The food catalogue is maintained by the developer (seed data), not by end users.

### 18.3 Unresolved Decisions (need your input)

| # | Decision | Recommendation |
|---|----------|----------------|
| U1 | **MEAL_ITEM primary key:** composite `(meal_id, food_id)` vs a surrogate ID | Composite key, which fits the brief's three-attribute table and prevents duplicate foods in a meal (users combine the quantity instead). A surrogate key would add a column not in the brief. |
| U2 | **Can users add their own foods?** | No for MVP (read-only catalogue). Adding user-owned foods would need a `user_id` column on FOOD, which changes the approved schema. |
| U3 | **Foods not measured in grams** (eggs, milk in ml, tablespoons) | Record everything in grams and note typical piece weights in the food name or UI hint (e.g. "Egg, boiled (1 large ≈ 50 g)"). A units system is out of scope. |
| U4 | **Daily nutrition targets:** the schema has no column for them | Either skip, or show fixed, clearly labelled optional defaults from config. Storing per-user targets would need a schema change (requires your approval). |
| U5 | **Allow future-dated meals/workouts?** | Disallow future dates for simplicity. |
| U6 | **Workout type:** preset dropdown only, or "Other" with custom text? | Dropdown plus a custom text box for "Other", stored in `workout_type`. |
| U7 | **Table naming:** `users` instead of `USER` | Use `users` to avoid reserved-word issues; the ER diagram labels it USER. |
| U8 | **Meal ordering within a day:** MEAL has no time column | Order by meal category (breakfast → snack) then `meal_id`. |
| U9 | **Tailwind approach** | Standalone CLI (Section 15.2). |

---

## 19. Final Deliverables and Project Acceptance Criteria

### 19.1 Deliverables
1. This PRD (approved version)
2. Confirmed database schema and ER diagram
3. `schema.sql` creation script and `seed_foods.sql` with documented sources
4. Working Flask application with templates, Tailwind CSS and JavaScript
5. `requirements.txt` and `.env.example`
6. Setup and run instructions (README)
7. Test plan and recorded test results
8. Short explanation of entities, relationships and workflow for the demonstration

### 19.2 Project Acceptance Checklist
- [ ] Users can register, log in, log out; passwords are hashed; duplicates are rejected.
- [ ] Protected pages are inaccessible when logged out; users cannot access each other's records.
- [ ] Meals can be created, viewed, edited and deleted, with multiple foods per meal.
- [ ] Nutrition totals match the formula in Section 12 for all test cases.
- [ ] Daily summary and dashboard read live data from MySQL; new users see an empty state.
- [ ] Workouts support full CRUD; type is stored in `workout.workout_type`.
- [ ] The database has exactly 5 tables with the specified relationships; foreign keys and deletion rules work; no image fields; no workout-type table.
- [ ] All 8 pages exist, share one design, and are usable on desktop and mobile.
- [ ] Server-side validation covers every input in Section 14.
- [ ] No credentials in source code; `.env.example` provided.
- [ ] All Must-have test cases pass and results are documented.
- [ ] No out-of-scope features have been introduced.

---

*End of document. Please review Section 18.3 and confirm or change the recommended decisions before implementation begins.*
