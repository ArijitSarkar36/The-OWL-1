"""Authentication, session management, and user profile routes."""

from collections import defaultdict, deque
from functools import wraps
import secrets
import time
from typing import Any
import urllib.parse

from flask import (
    Blueprint,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from app.services.auth_service import (
    DuplicateEmailError,
    authenticate_user,
    change_user_password,
    get_user_by_id,
    register_user,
    update_user_profile,
)
from app.utils.validators import (
    validate_login,
    validate_password_change,
    validate_profile_update,
    validate_registration,
)

auth_bp = Blueprint("auth", __name__)

# Simple sliding-window failed-login tracker per client IP
_FAILED_LOGINS: dict[str, deque[float]] = defaultdict(deque)
_LOGIN_WINDOW_SECONDS = 300
_MAX_FAILED_ATTEMPTS = 10


def _client_key() -> str:
    return request.remote_addr or "unknown"


def _prune_failed_logins(now: float) -> None:
    stale_keys = [
        k for k, dq in _FAILED_LOGINS.items()
        if not dq or (now - dq[-1] > _LOGIN_WINDOW_SECONDS)
    ]
    for k in stale_keys:
        _FAILED_LOGINS.pop(k, None)


def _is_rate_limited(key: str) -> bool:
    now = time.monotonic()
    _prune_failed_logins(now)
    attempts = _FAILED_LOGINS[key]
    while attempts and now - attempts[0] > _LOGIN_WINDOW_SECONDS:
        attempts.popleft()
    return len(attempts) >= _MAX_FAILED_ATTEMPTS


def _record_failed_login(key: str) -> None:
    _FAILED_LOGINS[key].append(time.monotonic())


def _clear_failed_logins(key: str) -> None:
    _FAILED_LOGINS.pop(key, None)


def _is_safe_next_url(target: str | None) -> bool:
    """Allow only local relative redirect paths to avoid open redirects."""
    if not target:
        return False
    if "\\" in target:
        return False
    parsed = urllib.parse.urlsplit(target)
    if parsed.scheme or parsed.netloc:
        return False
    return target.startswith("/") and not target.startswith("//")


def login_required(view):
    """Redirect unauthenticated visitors to the login page."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to continue.", "info")
            next_url = request.full_path.rstrip("?") if request.query_string else request.path
            return redirect(url_for("auth.login", next=next_url))
        return view(*args, **kwargs)

    return wrapped_view


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    """Register a new user account."""
    if session.get("user_id"):
        return redirect(url_for("dashboard.index"))

    form_data: dict[str, Any] = {}
    errors: dict[str, str] = {}

    if request.method == "POST":
        form_data = request.form.to_dict()
        cleaned, errors = validate_registration(form_data)
        if not errors:
            try:
                register_user(
                    full_name=cleaned["full_name"],
                    email=cleaned["email"],
                    password=cleaned["password"],
                    height_cm=cleaned["height_cm"],
                    weight_kg=cleaned["weight_kg"],
                )
            except DuplicateEmailError:
                errors["email"] = "An account with this email already exists."
            else:
                flash("Account created successfully. Please log in.", "success")
                return redirect(url_for("auth.login"))

    return render_template("auth/register.html", form_data=form_data, errors=errors)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    """Authenticate an existing user and start a fresh session."""
    if session.get("user_id"):
        return redirect(url_for("dashboard.index"))

    form_data: dict[str, Any] = {}
    errors: dict[str, str] = {}
    auth_error: str | None = None

    if request.method == "POST":
        client_key = _client_key()
        if _is_rate_limited(client_key):
            auth_error = "Too many failed login attempts. Please wait a few minutes and try again."
            return render_template(
                "auth/login.html",
                form_data=request.form.to_dict(),
                errors=errors,
                auth_error=auth_error,
            ), 429

        form_data = request.form.to_dict()
        cleaned, errors = validate_login(form_data)
        if not errors:
            user = authenticate_user(cleaned["email"], cleaned["password"])
            if user is None:
                _record_failed_login(client_key)
                auth_error = "Invalid email or password."
            else:
                _clear_failed_logins(client_key)
                # Regenerate session state on login to prevent session fixation
                session.clear()
                session["_csrf_token"] = secrets.token_hex(32)
                session["user_id"] = user["user_id"]
                session["user_name"] = user["full_name"]
                flash(f"Welcome back, {user['full_name']}.", "success")

                next_url = request.args.get("next") or request.form.get("next")
                if _is_safe_next_url(next_url):
                    return redirect(next_url)
                return redirect(url_for("dashboard.index"))
        else:
            _record_failed_login(client_key)
            auth_error = "Invalid email or password."

    return render_template(
        "auth/login.html",
        form_data=form_data,
        errors=errors,
        auth_error=auth_error,
    )


@auth_bp.route("/logout", methods=["POST"])
def logout():
    """Clear the user session and redirect to login."""
    session.clear()
    session["_csrf_token"] = secrets.token_hex(32)
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    """Display and update the logged-in user's profile and password."""
    user_id = int(session["user_id"])
    user = get_user_by_id(user_id)
    if user is None:
        session.clear()
        return redirect(url_for("auth.login"))

    profile_errors: dict[str, str] = {}
    password_errors: dict[str, str] = {}
    profile_form = {
        "full_name": user["full_name"],
        "height_cm": "" if user["height_cm"] is None else str(user["height_cm"]),
        "weight_kg": "" if user["weight_kg"] is None else str(user["weight_kg"]),
    }

    if request.method == "POST":
        action = request.form.get("action", "update_profile")
        if action == "update_profile":
            profile_form = request.form.to_dict()
            cleaned, profile_errors = validate_profile_update(profile_form)
            if not profile_errors:
                update_user_profile(
                    user_id=user_id,
                    full_name=cleaned["full_name"],
                    height_cm=cleaned["height_cm"],
                    weight_kg=cleaned["weight_kg"],
                )
                session["user_name"] = cleaned["full_name"]
                flash("Profile details updated.", "success")
                return redirect(url_for("auth.profile"))
        elif action == "change_password":
            cleaned_pw, password_errors = validate_password_change(request.form.to_dict())
            if not password_errors:
                updated = change_user_password(
                    user_id=user_id,
                    current_password=cleaned_pw["current_password"],
                    new_password=cleaned_pw["new_password"],
                )
                if not updated:
                    password_errors["current_password"] = "Current password is incorrect."
                else:
                    flash("Password updated successfully.", "success")
                    return redirect(url_for("auth.profile"))

    return render_template(
        "auth/profile.html",
        user=user,
        profile_form=profile_form,
        profile_errors=profile_errors,
        password_errors=password_errors,
    )

