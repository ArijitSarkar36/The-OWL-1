-- ============================================================================
-- Fitness & Nutrition Tracking Web Application
-- Database Schema (MySQL 8.0.16+ / WAMP)
-- Exactly 5 entities: users, foods, meals, meal_items, workouts
-- ============================================================================

CREATE DATABASE IF NOT EXISTS fitness_tracker
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE fitness_tracker;

-- 1. USER (users)
-- Stores individual account credentials (salted hash only) and optional body metrics.
CREATE TABLE IF NOT EXISTS users (
  user_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(100) NOT NULL,
  email VARCHAR(255) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  height_cm DECIMAL(5,2) NULL CHECK (height_cm IS NULL OR (height_cm > 0 AND height_cm <= 300)),
  weight_kg DECIMAL(5,2) NULL CHECK (weight_kg IS NULL OR (weight_kg > 0 AND weight_kg <= 500)),
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- 2. FOOD (foods)
-- Shared read-only reference catalogue with nutrition values per 100 g.
CREATE TABLE IF NOT EXISTS foods (
  food_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  food_name VARCHAR(150) NOT NULL UNIQUE,
  calories_per_100g DECIMAL(7,2) NOT NULL CHECK (calories_per_100g >= 0),
  protein_per_100g DECIMAL(6,2) NOT NULL CHECK (protein_per_100g >= 0),
  carbs_per_100g DECIMAL(6,2) NOT NULL CHECK (carbs_per_100g >= 0),
  fat_per_100g DECIMAL(6,2) NOT NULL CHECK (fat_per_100g >= 0)
) ENGINE=InnoDB;

-- 3. MEAL (meals)
-- Stores one meal event for a specific user, date, and category.
CREATE TABLE IF NOT EXISTS meals (
  meal_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  user_id INT UNSIGNED NOT NULL,
  meal_date DATE NOT NULL,
  meal_type ENUM('breakfast', 'lunch', 'dinner', 'snack') NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_meals_user
    FOREIGN KEY (user_id) REFERENCES users(user_id)
    ON DELETE CASCADE,
  INDEX idx_meals_user_date (user_id, meal_date)
) ENGINE=InnoDB;

-- 4. MEAL_ITEM (meal_items)
-- Junction table resolving M:N between meals and foods with quantity in grams.
-- Composite PK (meal_id, food_id) prevents duplicate foods inside the same meal.
CREATE TABLE IF NOT EXISTS meal_items (
  meal_id INT UNSIGNED NOT NULL,
  food_id INT UNSIGNED NOT NULL,
  quantity_g DECIMAL(7,2) NOT NULL CHECK (quantity_g > 0 AND quantity_g <= 10000),
  PRIMARY KEY (meal_id, food_id),
  CONSTRAINT fk_meal_items_meal
    FOREIGN KEY (meal_id) REFERENCES meals(meal_id)
    ON DELETE CASCADE,
  CONSTRAINT fk_meal_items_food
    FOREIGN KEY (food_id) REFERENCES foods(food_id)
    ON DELETE RESTRICT,
  INDEX idx_meal_items_food (food_id)
) ENGINE=InnoDB;

-- 5. WORKOUT (workouts)
-- Each row represents one exercise entry logged by a user.
-- workout_type is stored directly here (no separate workout_type table).
CREATE TABLE IF NOT EXISTS workouts (
  workout_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
  user_id INT UNSIGNED NOT NULL,
  workout_date DATE NOT NULL,
  workout_type VARCHAR(50) NOT NULL,
  exercise_name VARCHAR(100) NOT NULL,
  sets SMALLINT UNSIGNED NULL CHECK (sets IS NULL OR sets > 0),
  reps SMALLINT UNSIGNED NULL CHECK (reps IS NULL OR reps > 0),
  weight_kg DECIMAL(6,2) NULL CHECK (weight_kg IS NULL OR weight_kg >= 0),
  duration_minutes SMALLINT UNSIGNED NOT NULL CHECK (duration_minutes > 0 AND duration_minutes <= 1440),
  notes TEXT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_workouts_user
    FOREIGN KEY (user_id) REFERENCES users(user_id)
    ON DELETE CASCADE,
  INDEX idx_workouts_user_date (user_id, workout_date)
) ENGINE=InnoDB;

