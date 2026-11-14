"""Application configuration loaded from environment variables."""

import os
import secrets
import warnings
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def _as_bool(value: str | None, default: bool = False) -> bool:
    """Parse common truthy strings from environment variables."""
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _get_secret_key() -> str:
    key = os.environ.get("SECRET_KEY")
    if not key:
        warnings.warn(
            "SECRET_KEY not set in environment or .env file! Using an ephemeral random key.",
            RuntimeWarning,
            stacklevel=2,
        )
        key = secrets.token_hex(32)
    return key


class Config:
    """Default configuration for the Fitness & Nutrition Tracker."""

    SECRET_KEY = _get_secret_key()
    DEBUG = _as_bool(os.environ.get("FLASK_DEBUG"), default=False)

    # Session cookie hardening
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = _as_bool(os.environ.get("SESSION_COOKIE_SECURE"), default=False)

    # CSRF protection toggle (enabled in production and development)
    CSRF_ENABLED = True

    # MySQL database connection settings
    DB_HOST = os.environ.get("DB_HOST", "127.0.0.1")
    DB_PORT = int(os.environ.get("DB_PORT", "3306"))
    DB_NAME = os.environ.get("DB_NAME", "fitness_tracker")
    DB_USER = os.environ.get("DB_USER", "root")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "")

    # Optional non-prescriptive daily reference values for visual progress bars only
    DEFAULT_DAILY_TARGETS = {
        "calories": 2000,
        "protein": 75,
        "carbs": 250,
        "fat": 65,
    }

    # Pagination defaults
    ITEMS_PER_PAGE = 12


class TestingConfig(Config):
    """Configuration overrides used during automated tests."""

    TESTING = True
    SECRET_KEY = "test-secret-key"
    CSRF_ENABLED = False

