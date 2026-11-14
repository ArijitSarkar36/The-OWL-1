"""Authentication and user profile service logic."""

from typing import Any

from mysql.connector import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from app.db import execute_write, query_one


class DuplicateEmailError(Exception):
    """Raised when attempting to register with an already-used email address."""


def register_user(
    full_name: str,
    email: str,
    password: str,
    height_cm: Any = None,
    weight_kg: Any = None,
) -> int:
    """Create a new user account with a salted password hash and return user_id."""
    existing = query_one("SELECT user_id FROM users WHERE email = %s", (email,))
    if existing is not None:
        raise DuplicateEmailError("An account with that email already exists.")

    password_hash = generate_password_hash(password)
    try:
        user_id, _ = execute_write(
            """
            INSERT INTO users (full_name, email, password_hash, height_cm, weight_kg)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (full_name, email, password_hash, height_cm, weight_kg),
        )
        return user_id
    except IntegrityError as exc:
        if getattr(exc, "errno", None) == 1062:
            raise DuplicateEmailError("An account with that email already exists.") from exc
        raise


def authenticate_user(email: str, password: str) -> dict[str, Any] | None:
    """Verify email and password against stored hash; return safe user dict or None."""
    user = query_one(
        """
        SELECT user_id, full_name, email, password_hash, height_cm, weight_kg
        FROM users
        WHERE email = %s
        """,
        (email,),
    )
    if user is None:
        return None
    if not check_password_hash(user["password_hash"], password):
        return None

    return {
        "user_id": user["user_id"],
        "full_name": user["full_name"],
        "email": user["email"],
        "height_cm": user["height_cm"],
        "weight_kg": user["weight_kg"],
    }


def get_user_by_id(user_id: int) -> dict[str, Any] | None:
    """Return user profile information excluding password hash."""
    return query_one(
        """
        SELECT user_id, full_name, email, height_cm, weight_kg, created_at
        FROM users
        WHERE user_id = %s
        """,
        (user_id,),
    )


def update_user_profile(
    user_id: int,
    full_name: str,
    height_cm: Any = None,
    weight_kg: Any = None,
) -> bool:
    """Update the logged-in user's name and optional body measurements."""
    _, rowcount = execute_write(
        """
        UPDATE users
        SET full_name = %s, height_cm = %s, weight_kg = %s
        WHERE user_id = %s
        """,
        (full_name, height_cm, weight_kg, user_id),
    )
    return rowcount >= 0


def change_user_password(
    user_id: int,
    current_password: str,
    new_password: str,
) -> bool:
    """Verify current password and store a new hashed password."""
    user = query_one(
        "SELECT password_hash FROM users WHERE user_id = %s",
        (user_id,),
    )
    if user is None or not check_password_hash(user["password_hash"], current_password):
        return False

    new_hash = generate_password_hash(new_password)
    execute_write(
        "UPDATE users SET password_hash = %s WHERE user_id = %s",
        (new_hash, user_id),
    )
    return True

