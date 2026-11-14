# TECH_STACK.md

**Project:** Fitness & Nutrition Tracking Web Application
**Type:** BCA University Minor Project
**Purpose of this document:** The technical reference for the whole project. It explains what we use, why we use it, how the parts fit together, and which decisions are still waiting for approval.

> **How to read this document**
> - **[CONFIRMED]** means the decision has been made and is a project requirement.
> - **[RECOMMENDATION]** means it is a suggestion that still needs approval. It is not a requirement yet.

---

## 1. Project Overview

The application helps registered users manage their daily nutrition and fitness activities in one place.

**Core features:**

- Create an account and log in securely.
- Track daily food consumption.
- Monitor calories and macronutrients.
- Keep meal records and a food consumption history.
- Record workouts and exercises.
- Track sets, repetitions and weights used during workouts.
- View fitness and nutrition information on a dashboard.

**Design goals:** The architecture must be practical, understandable, lightweight and suitable for a BCA minor project. Every technology in this document is here because the core features need it.

---

## 2. Technology Stack Summary

| Layer | Technology | Status |
|---|---|---|
| Page structure | HTML5 | [CONFIRMED] |
| Styling & responsive design | Tailwind CSS | [CONFIRMED] |
| Frontend interaction | Vanilla JavaScript | [CONFIRMED] |
| Backend language | Python 3 | [CONFIRMED] |
| Backend framework | Flask | [CONFIRMED] |
| Database | MySQL | [CONFIRMED] |
| Local database service | WAMP Server (Windows) | [CONFIRMED] |
| Database administration | phpMyAdmin | [CONFIRMED] |
| Code editor | Visual Studio Code | [CONFIRMED] |
| Version control | Git | [CONFIRMED] |

> **Important clarification [CONFIRMED]:** Flask runs its own development server. WAMP is used **only** to provide the local MySQL service and phpMyAdmin. **Apache and PHP are not required** to run the Flask application.

**Small supporting items (not new "technologies"):**
These are needed only to make the confirmed stack work. All of them are **[RECOMMENDATION]**.

| Item | Why it is needed |
|---|---|
| A Python MySQL driver (for example `mysql-connector-python`) | Flask/Python cannot talk to MySQL without a driver library. |
| Werkzeug password helpers (installed automatically with Flask) | Used for password hashing. No extra install needed. |
| A way to read a `.env` file (for example `python-dotenv`) | Keeps database credentials and the secret key out of the code. |

---

## 3. Explanation of Each Technology

### HTML5 [CONFIRMED]
**Role:** Defines the structure of every page.
**Why it is required:** Browsers only understand HTML, CSS and JavaScript. HTML provides the forms (register, login, add meal, log workout), tables (meal history) and page layout (dashboard sections).
**In this project:** Flask sends HTML pages to the browser. A "Log Workout" page is an HTML form with fields for exercise name, sets, reps and weight.

### Tailwind CSS [CONFIRMED]
**Role:** Styling and responsive design.
**Why it is preferred over writing all CSS manually:** Tailwind gives ready-made utility classes (for example spacing, colours, flexbox, grids). You style elements directly in the HTML without managing large custom CSS files. Built-in responsive prefixes make it easier for the dashboard to work on both phones and desktops.
**In this project:** The dashboard can show calorie cards in a single column on a phone and in a row on a laptop, using only classes in the HTML.

> **[RECOMMENDATION] How to load Tailwind:** Since Node.js is not part of this project, the simplest approach for development is to load Tailwind through its CDN script in the base template. A Node-based build step is **not** adopted. If a compiled CSS build is wanted later, it needs separate approval.

### Vanilla JavaScript [CONFIRMED]
**Role:** Frontend interactions, form validation and dynamic updates.
**Why it is sufficient:** The app is a set of forms and a dashboard. These need only small, focused scripts, so no frontend framework is needed.
**In this project:**
- Check that the registration form is filled in correctly before it is submitted.
- Add or remove food rows while building a meal.
- Update the running calorie total on the page when the quantity changes.
- Show or hide success and error messages.

> Frontend validation is for user convenience only. The backend must always validate again (see Section 8).

### Python 3 [CONFIRMED]
**Role:** Backend logic.
**Why it is suitable:** Python is readable and beginner-friendly, which suits a student project. It handles the logic the app needs.
**In this project:**
- Calculate total calories and macronutrients for a meal (quantity × nutrition values).
- Add up the day's totals for the dashboard.
- Check login details and password hashes.
- Validate submitted data.

### Flask [CONFIRMED]
**Role:** The web framework that receives requests and returns responses.
**Why Flask instead of a heavier framework:** Flask is small and simple. It provides routing, templates and sessions without forcing a large project structure. That keeps the code easy to understand and explain in a viva.
**In this project:** A route such as `/meals/add` receives the submitted meal form, validates it, saves it to MySQL and returns the updated page.

### MySQL [CONFIRMED]
**Role:** Relational database for permanent storage.
**Why it is appropriate:** The data is naturally related. A user has many meals, a meal has many food items, and a user has many workouts. Relational tables, primary keys and foreign keys model this clearly. MySQL also supports totals and grouping (for example "total calories for today").

### WAMP Server [CONFIRMED]
**Role:** Provides the local MySQL service on Windows.
**Why it is used:** It installs and runs MySQL on a Windows machine without manual setup. Only the MySQL part is used. Apache and PHP stay unused by this project.

### phpMyAdmin [CONFIRMED]
**Role:** Web-based database administration.
**Why it is used:** It lets you create the database and tables, inspect saved rows, and test queries. This is useful for checking that a saved meal really appears in `meal_items`.

### Visual Studio Code [CONFIRMED]
**Role:** The code editor for the Python, HTML, JavaScript and SQL files.

### Git [CONFIRMED]
**Role:** Version control.
**Why it is useful:** It records the project's history, lets you undo mistakes and lets you try new features safely. For example, you can build the workout module in its own branch and merge it only when it works. Commit history also shows your development progress.

---

## 4. Application Architecture

### How the components communicate

1. **HTML, Tailwind CSS and JavaScript** form the frontend that runs in the user's browser.
2. **Flask** receives HTTP requests from the frontend (page loads and form submissions).
3. **Python** handles application logic, authentication, validation and calculations.
4. **Flask communicates with MySQL** through a database connection.
5. **MySQL** stores and retrieves user, food, meal and workout information.
6. **Flask returns the response** (an HTML page or a message) to the frontend.

### Example: a user adds a meal

1. The user fills in the "Add Meal" form in the browser.
2. JavaScript checks the fields (for example, quantity is a positive number).
3. The browser sends a request to Flask.
4. Flask confirms the user is logged in and validates the data again.
5. Python saves the meal and its items to MySQL using parameterized queries.
6. Flask returns the updated page, and the dashboard shows the new calorie total.

### Architecture diagram

```mermaid
flowchart LR
    subgraph Browser["Frontend (Browser)"]
        A["HTML5 Pages"]
        B["Tailwind CSS"]
        C["Vanilla JavaScript"]
    end

    subgraph Server["Backend (Flask Dev Server)"]
        D["Flask Routes"]
        E["Python Logic<br/>Auth, Validation, Calculations"]
    end

    subgraph DB["Database (WAMP)"]
        F[("MySQL")]
        G["phpMyAdmin<br/>(admin tool)"]
    end

    A --- B
    A --- C
    C -->|"HTTP Request"| D
    D --> E
    E -->|"Parameterized SQL"| F
    F -->|"Query Results"| E
    E --> D
    D -->|"HTTP Response (HTML)"| A
    G -.->|"Manage / Inspect"| F
```

---

## 5. Database Overview

**Database system:** MySQL (run through WAMP, managed with phpMyAdmin).

### 5.1 Confirmed database decisions

- **[CONFIRMED]** Height is stored in **centimetres**.
- **[CONFIRMED]** Weight is stored in **kilograms**.
- **[CONFIRMED]** There is **no** separate `WORKOUT_TYPE` table. The workout type is stored directly in the `WORKOUT` table.
- **[CONFIRMED]** The database supports **multiple users independently**.
- **[CONFIRMED]** A meal supports **multiple food items and their quantities**.
- **[CONFIRMED]** Primary keys, foreign keys and appropriate data types are used.
- **[CONFIRMED]** Passwords are **never** stored in plain text. Only password hashes are stored.
- **[CONFIRMED]** Each row in the `workouts` table represents **one exercise entry**.
- **[CONFIRMED]** Nutritional values in `foods` are stored **per 100 g**. Values for a meal item are calculated from the `quantity_g` stored in `meal_items`.
- **[CONFIRMED]** `foods` is a **shared table** available to all users. **User-specific custom foods are not part of the initial version.**
- **[CONFIRMED]** Meal nutritional values and daily totals are **calculated dynamically**. Redundant calculated totals are not stored.
- **[CONFIRMED]** Delete rules: deleting a `meals` record also deletes its `meal_items` (`ON DELETE CASCADE`). A `foods` record that is referenced by existing meal entries cannot be deleted (`ON DELETE RESTRICT`).
- **[CONFIRMED]** Table names are lowercase and plural: `users`, `foods`, `meals`, `meal_items`, `workouts`.

### 5.2 Planned entities

| Entity | Purpose |
|---|---|
| **USER** (`users`) | Stores account details and body measurements. Every other record belongs to a user directly or indirectly. |
| **FOOD** (`foods`) | A shared list of food items with nutrition information (calories and macronutrients) per 100 g. Used by all users. |
| **MEAL** (`meals`) | Stores one meal event for one user (for example, "Breakfast on 11 Nov"). |
| **MEAL_ITEM** (`meal_items`) | Links a meal to the foods eaten in it, with the quantity of each. This allows many foods per meal. |
| **WORKOUT** (`workouts`) | Stores workout records. Each row is one exercise entry, including the workout type, sets, reps and weight used. |

### 5.3 Likely relationships

```mermaid
erDiagram
    USER ||--o{ MEAL : "logs"
    USER ||--o{ WORKOUT : "records"
    MEAL ||--|{ MEAL_ITEM : "contains"
    FOOD ||--o{ MEAL_ITEM : "is used in"
```

- One **USER** has many **MEALS** (one-to-many).
- One **USER** has many **WORKOUTS** (one-to-many).
- One **MEAL** has one or more **MEAL_ITEMS** (one-to-many).
- One **FOOD** can appear in many **MEAL_ITEMS** (one-to-many).
- **MEAL** and **FOOD** have a many-to-many relationship, which `MEAL_ITEM` resolves.

**Delete rules [CONFIRMED]:**

| Relationship | Rule | Effect |
|---|---|---|
| `meal_items.meal_id` → `meals.meal_id` | `ON DELETE CASCADE` | Deleting a meal automatically deletes its meal items. |
| `meal_items.food_id` → `foods.food_id` | `ON DELETE RESTRICT` | A food used in any meal entry cannot be deleted. MySQL blocks the delete. |

The delete rule for `users` → `meals` / `workouts` is not decided yet (see Section 5.6).

### 5.4 Suggested columns **[RECOMMENDATION]**

The table names, the one-row-per-exercise structure, the per-100 g nutrition values and the delete rules are **[CONFIRMED]** (see Section 5.1). The exact **column names, data types and lengths** below remain **[RECOMMENDATION]** until the tables are created.

**USER** (`users`)

| Column | Suggested type | Notes |
|---|---|---|
| `user_id` | INT, PK, AUTO_INCREMENT | |
| `full_name` | VARCHAR(100) | |
| `email` | VARCHAR(150), UNIQUE | Used to log in |
| `password_hash` | VARCHAR(255) | Hash only, never the password |
| `height_cm` | DECIMAL(5,2) | Centimetres [CONFIRMED unit] |
| `weight_kg` | DECIMAL(5,2) | Kilograms [CONFIRMED unit] |
| `created_at` | TIMESTAMP | Default: current time |

**FOOD** (`foods`)

| Column | Suggested type | Notes |
|---|---|---|
| `food_id` | INT, PK, AUTO_INCREMENT | |
| `food_name` | VARCHAR(150) | |
| `calories` | DECIMAL(7,2) | Per 100 g [CONFIRMED basis] |
| `protein_g` | DECIMAL(6,2) | Per 100 g |
| `carbs_g` | DECIMAL(6,2) | Per 100 g |
| `fat_g` | DECIMAL(6,2) | Per 100 g |

**MEAL** (`meals`)

| Column | Suggested type | Notes |
|---|---|---|
| `meal_id` | INT, PK, AUTO_INCREMENT | |
| `user_id` | INT, FK → users | Owner of the meal |
| `meal_type` | VARCHAR(20) | e.g. breakfast, lunch, dinner, snack |
| `meal_date` | DATE | |
| `created_at` | TIMESTAMP | |

**MEAL_ITEM** (`meal_items`)

| Column | Suggested type | Notes |
|---|---|---|
| `meal_item_id` | INT, PK, AUTO_INCREMENT | |
| `meal_id` | INT, FK → meals | `ON DELETE CASCADE` [CONFIRMED] |
| `food_id` | INT, FK → foods | `ON DELETE RESTRICT` [CONFIRMED] |
| `quantity_g` | DECIMAL(7,2) | Amount eaten in grams. Used to calculate nutrition from the per-100 g values |

**WORKOUT** (`workouts`)

| Column | Suggested type | Notes |
|---|---|---|
| `workout_id` | INT, PK, AUTO_INCREMENT | |
| `user_id` | INT, FK → users | Owner of the workout |
| `workout_date` | DATE | |
| `workout_type` | VARCHAR(50) | Stored directly here [CONFIRMED: no separate table] |
| `exercise_name` | VARCHAR(100) | One row = one exercise entry [CONFIRMED] |
| `sets` | INT | |
| `reps` | INT | |
| `weight_kg` | DECIMAL(6,2) | Weight lifted, in kilograms |
| `created_at` | TIMESTAMP | |

### 5.5 Approved database decisions

These were previously pending and are now **APPROVED**.

| # | Decision | Status |
|---|---|---|
| 1 | One row per exercise in the `workouts` table. | APPROVED |
| 2 | Nutritional values are stored per 100 g in `foods`. Values are calculated from the quantity in `meal_items`. Example: 150 g of a food with 200 kcal per 100 g gives 300 kcal. | APPROVED |
| 3 | `foods` is one shared table for all users. User-specific custom foods are **not** implemented in the initial version. | APPROVED |
| 4 | Meal nutritional values and daily totals are calculated dynamically (using SQL or Python). Redundant totals are not stored. | APPROVED |
| 5 | `meal_items` use `ON DELETE CASCADE` when the parent meal is deleted. `foods` referenced by existing meal entries use `ON DELETE RESTRICT`. | APPROVED |
| 6 | Lowercase plural table names: `users`, `foods`, `meals`, `meal_items`, `workouts`. | APPROVED |

> **Consequence of decision 4:** because totals are calculated from the current food values, changing a food's nutrition values would also change the totals of past meals that use it. This is why the open decision about editing foods (item 3 below) matters.

### 5.6 Unresolved database decisions **[OPEN]**

These still need a decision. The suggestions are **[RECOMMENDATION]** only.

| # | Open question | Suggestion |
|---|---|---|
| 1 | **Deleting a user:** what should happen to that user's meals and workouts? | Either apply `ON DELETE CASCADE` from `users` to `meals` and `workouts` (and so to `meal_items`), or do not offer account deletion in the initial version. |
| 2 | **Who adds foods to the shared `foods` table?** Custom foods per user are excluded, so the source of foods must be defined. | Pre-load foods through `database/schema.sql` or phpMyAdmin. Decide later whether logged-in users may also add foods to the shared list. |
| 3 | **Can existing foods be edited or deleted** from inside the application? | Do not offer food editing in the initial version. Corrections can be made through phpMyAdmin. The `RESTRICT` rule already blocks deleting foods that are in use. |
| 4 | **Column details:** final column names, data types, lengths, and whether `meal_type` and `workout_type` use a fixed list of values or free text. | Use the columns in Section 5.4. Fixed values for `meal_type` are suggested. `workout_type` stays a simple column in `workouts` (no separate table). |

---

## 6. Suggested Folder Structure **[RECOMMENDATION]**

```text
fitness_tracker/
│
├── run.py                   # Starts the Flask development server
├── config.py                # Loads settings (secret key, DB details) from environment
├── requirements.txt         # List of Python packages
├── .env                     # Real secrets (NEVER committed to Git)
├── .env.example             # Sample .env with fake values (safe to commit)
├── .gitignore               # Files Git must ignore (.env, venv, __pycache__)
│
├── app/
│   ├── __init__.py          # Creates the Flask app and registers the route groups
│   ├── db.py                # Database connection logic
│   │
│   ├── routes/              # Flask routes (URL handling)
│   │   ├── auth.py          # Register, login, logout
│   │   ├── nutrition.py     # Foods, meals, meal items
│   │   ├── workouts.py      # Workout records
│   │   └── dashboard.py     # Dashboard summary page
│   │
│   ├── services/            # Application logic (calculations, validation, queries)
│   │   ├── auth_service.py
│   │   ├── nutrition_service.py
│   │   └── workout_service.py
│   │
│   ├── templates/           # HTML pages (Flask templates)
│   │   ├── base.html        # Shared layout (navbar, Tailwind, scripts)
│   │   ├── auth/            # login.html, register.html
│   │   ├── nutrition/       # meals and food pages
│   │   ├── workouts/        # workout pages
│   │   └── dashboard.html
│   │
│   └── static/
│       ├── css/             # Small custom CSS (only if Tailwind is not enough)
│       └── js/              # Vanilla JavaScript files
│
└── database/
    └── schema.sql           # CREATE TABLE statements for the database
```

### Purpose of the important parts

| Item | Purpose |
|---|---|
| `run.py` | Entry point used to start the app. |
| `config.py` | Keeps configuration in one place and reads values from environment variables. |
| `.env` / `.env.example` | Secret settings stay out of the source code. The example file shows which settings are needed. |
| `app/__init__.py` | Builds the Flask app and connects the route files. |
| `app/db.py` | One place for opening and closing database connections, so queries are not scattered. |
| `app/routes/` | Each file handles the URLs of one feature area and keeps them short. They call the services. |
| `app/services/` | Holds the real logic: calculating calories, validating input, running SQL. This keeps routes small and easy to read. |
| `app/templates/` | HTML pages. `base.html` avoids repeating the same header and footer on every page. |
| `app/static/` | Files the browser downloads directly (JavaScript and any custom CSS). |
| `database/schema.sql` | Stores the table definitions so the database can be recreated or shared via Git. |

> The structure uses only three simple layers (routes → services → database). No extra architectural layers are planned.

---

## 7. Functional Responsibilities Summary

| Task in the app | Handled by |
|---|---|
| Showing the "Add Meal" form | HTML + Tailwind CSS |
| Checking a field is not empty before submit | Vanilla JavaScript |
| Adding another food row to a meal | Vanilla JavaScript |
| Receiving the submitted meal | Flask route |
| Re-validating data and calculating calories | Python (service) |
| Saving meal and meal items | Python → MySQL |
| Hashing and checking passwords | Python (Werkzeug helpers) |
| Inspecting saved data while developing | phpMyAdmin |
| Tracking changes to the source code | Git |

---

## 8. Security and Development Practices

All items below are **[RECOMMENDATION]** unless stated otherwise. The rule "never store plain-text passwords" is **[CONFIRMED]**.

### 8.1 Password hashing
- Never store plain-text passwords **[CONFIRMED]**.
- Hash the password with a salted hashing method before saving it. Werkzeug (installed with Flask) provides `generate_password_hash` and `check_password_hash` for this.
- Store only the result in `password_hash`.
- On login, compare the entered password against the stored hash. Never decrypt or display it.

### 8.2 SQL injection prevention
- Always use **parameterized queries**, where the SQL has placeholders and the values are passed separately.
- Never build SQL by joining strings with user input.

```text
Bad  : "SELECT ... WHERE email = '" + email + "'"     (unsafe)
Good : "SELECT ... WHERE email = %s", (email,)         (safe)
```

### 8.3 Input validation
- Validate in **both** places: JavaScript (for quick feedback) and Python (for real security).
- Backend checks should include: required fields present, correct data types, sensible ranges (for example, quantity above 0, calories not negative, height and weight within realistic limits), maximum text lengths, valid email format, and unique email on registration.

### 8.4 Session management
- Use Flask's session to remember the logged-in user (store `user_id`).
- Use a strong, secret `SECRET_KEY` because it signs the session cookie.
- Clear the session on logout.
- Require login for every page except register and login.

### 8.5 Environment variables
- Keep the database host, name, user, password and the Flask secret key in a `.env` file.
- Add `.env` to `.gitignore` so it is never uploaded.
- Commit `.env.example` with fake values so others know which settings are needed.

### 8.6 Protecting user-specific records
- Every meal and workout belongs to a `user_id`.
- Take the user ID **from the session**, never from the form or URL.
- Include the user check in the query. Example: fetch a meal by `meal_id` **and** `user_id`, so one user cannot open or edit another user's data by changing an ID in the URL.
- `meal_items` are protected through their parent meal. Always confirm the parent `meals` record belongs to the logged-in user.
- `foods` is shared reference data and is not owned by any user. The ownership check applies to `meals` and `workouts`.

### 8.7 Error handling
- Wrap database operations in `try/except` blocks and close connections properly.
- Show users friendly messages. Never show raw error details or SQL to them.
- Log technical details on the server side for debugging.
- Provide simple custom pages for common errors (for example 404 and 500).
- Turn Flask debug mode off outside local development.

### 8.8 Database user (recommended)
- A WAMP MySQL installation often starts with a default administrator account. Create a separate MySQL user for this project with access to this database only, and use it in `.env`.

---

## 9. Development Environment and Setup

### Intended environment

| Item | Choice |
|---|---|
| Operating system | Windows |
| Editor | Visual Studio Code |
| Python | Python 3 with a virtual environment |
| Web framework install | Flask via `pip` |
| Database | MySQL running through WAMP |
| Database admin | phpMyAdmin |
| Version control | Git |

### Essential commands
Run these in the VS Code terminal, inside the project folder (examples use Windows Command Prompt/PowerShell style).

```bash
# 1. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate

# 2. Install Flask
pip install flask

# 3. [RECOMMENDATION] Install the supporting packages
pip install mysql-connector-python python-dotenv

# 4. Save the package list
pip freeze > requirements.txt

# 5. Start the Flask development server (once the app exists)
flask --app run run --debug

# 6. Git basics
git init
git add .
git commit -m "Initial project setup"
```

### Daily workflow
1. Start WAMP and confirm the MySQL service is running.
2. Open phpMyAdmin in the browser (usually at `http://localhost/phpmyadmin`) to manage the database.
3. Activate the virtual environment in VS Code.
4. Start the Flask server and open the address it prints in the terminal.
5. Commit working changes to Git regularly.

> Remember: Flask runs on its own server. Apache is not used to serve this application.

---

## 10. Coding Conventions **[RECOMMENDATION]**

### Python
- Files, functions and variables use `snake_case` (for example `calculate_meal_calories`).
- Classes (if any) use `PascalCase`.
- Constants use `UPPER_CASE`.
- Use 4 spaces for indentation, and keep lines reasonably short (about 79–100 characters).
- Each function does one job.

### HTML
- Use semantic tags (`header`, `nav`, `main`, `section`, `footer`, `form`) where suitable.
- Use lowercase tag and attribute names, with consistent indentation.
- Give every form field a `label`.
- Use meaningful `id` values and keep them in `kebab-case` (for example `meal-form`).
- Put shared layout in `base.html` and extend it in other pages.

### JavaScript
- Variables and functions use `camelCase` (for example `updateCalorieTotal`).
- Use `const` and `let`. Do not use `var`.
- Keep scripts in `static/js/`, separate by feature (for example `meals.js`, `workouts.js`), not inside HTML.
- Keep functions small and single-purpose.

### Database
- Table and column names use `snake_case`, in lowercase.
- Tables use lowercase plural names: `users`, `foods`, `meals`, `meal_items`, `workouts` **[CONFIRMED]**.
- Primary keys follow the `<entity>_id` pattern (for example `meal_id`).
- Foreign keys use the same name as the key they reference (for example `user_id`).
- Include units in column names where it helps (`height_cm`, `weight_kg`, `quantity_g`).

### File organization
- One route file per feature area; business logic goes in services.
- Templates are grouped in folders by feature.
- Do not put secrets, `venv/` or `__pycache__/` in Git.

### Comments
- Explain **why** something is done, not what is obvious.
- Add a short docstring to each function describing its purpose, inputs and result.
- Use simple English.

### Reusable functions
- Put repeated work (database connection, input checks, login-required check) in one function or helper and reuse it.
- If you copy the same code a third time, make it a function.

### Git
- Commit small, working changes with clear messages (for example `Add meal item validation`).
- Use a branch per feature where practical.

---

## 11. Scope Limitations

The following are **out of scope**:

- No food image uploads.
- No food image recognition.
- No AI-based food analysis.
- No unnecessary machine learning functionality.
- No separate workout type table. Workout type is stored in the `workouts` table.
- No user-specific custom foods in the initial version. The `foods` table is shared by all users.
- No technologies that are not required for the project's core functionality.
- No frontend frameworks (React, Angular, Vue), no Node.js, no PHP and no Django. They are **not** part of this project.

> Any optional feature or extra technology is **not approved** unless it is explicitly approved later and recorded in Section 12.

---

## 12. Technical Decisions and Assumptions

### 12.1 Confirmed decisions

| # | Decision |
|---|---|
| 1 | Frontend: HTML5, Tailwind CSS, Vanilla JavaScript. |
| 2 | Backend: Python 3 with Flask. |
| 3 | Database: MySQL, run locally through WAMP on Windows, administered with phpMyAdmin. |
| 4 | Tools: Visual Studio Code and Git. |
| 5 | Flask uses its own development server. Apache and PHP are not needed. |
| 6 | Entities: USER, FOOD, MEAL, MEAL_ITEM, WORKOUT. |
| 7 | Height in centimetres. Weight in kilograms. |
| 8 | No separate WORKOUT_TYPE table. Workout type is stored in WORKOUT. |
| 9 | Multiple users are supported independently. |
| 10 | A meal supports multiple food items with quantities. |
| 11 | Passwords are hashed. Plain-text passwords are never stored. |
| 12 | Out-of-scope items in Section 11 are excluded. |
| 13 | One row per exercise in `workouts`. |
| 14 | Nutrition values are stored per 100 g in `foods` and calculated using the quantity in `meal_items`. |
| 15 | `foods` is shared by all users. No user-specific custom foods in the initial version. |
| 16 | Meal values and daily totals are calculated dynamically. Redundant totals are not stored. |
| 17 | `meal_items` use `ON DELETE CASCADE` from `meals`. `foods` used in meal entries use `ON DELETE RESTRICT`. |
| 18 | Table names: `users`, `foods`, `meals`, `meal_items`, `workouts`. |

### 12.2 Recommendations awaiting approval

| # | Recommendation |
|---|---|
| 1 | Use a Python MySQL driver (for example `mysql-connector-python`) to connect Flask to MySQL. |
| 2 | Use `python-dotenv` (or an equivalent) to load `.env` values. |
| 3 | Load Tailwind CSS through its CDN script during development, with no Node.js build step. |
| 4 | Use the folder structure in Section 6 (routes → services → database). |
| 5 | Use the suggested column names, data types and lengths in Section 5.4. |
| 6 | Create a dedicated MySQL user for this project. |
| 7 | Use the coding conventions in Section 10. |

### 12.3 Unresolved decisions

The open database questions in Section 5.6 are still unresolved:
deleting a user, how the shared `foods` table is populated, whether foods can be edited in the application, and the final column details.

### 12.4 Assumptions

- The project is built and demonstrated on a single Windows computer.
- The app is used locally for the university project and is not a production deployment. Production hosting is outside the current scope.
- The shared `foods` table will be filled by an approach still to be decided (see Section 5.6). Importing external food databases is not planned.
- Features beyond those listed in Section 1 are not approved.

---

*End of TECH_STACK.md*
