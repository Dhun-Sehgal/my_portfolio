"""Login state, CSRF, rate limiting and response headers."""
import hmac
import secrets
from datetime import timedelta
from functools import lru_cache
from urllib.parse import urlsplit

from flask import current_app, g, jsonify, request, session
from sqlalchemy import delete, func, select
from werkzeug.security import check_password_hash, generate_password_hash

from .models import LoginAttempt, Owner, now

MIN_PASSWORD = 12
WINDOW = timedelta(minutes=15)
MAX_PER_IP = 5
MAX_TOTAL = 60


def hash_password(password: str) -> str:
    if not isinstance(password, str) or not MIN_PASSWORD <= len(password) <= 200:
        raise ValueError(f"Use a password of at least {MIN_PASSWORD} characters.")
    return generate_password_hash(password, method="scrypt")


@lru_cache
def _decoy() -> str:
    return generate_password_hash(secrets.token_hex(16), method="scrypt")


def check_login(db, email, password):
    """Same work whether or not the email exists, so timing reveals nothing."""
    owner = db.scalars(select(Owner).where(Owner.email == email.strip().lower())).first()
    ok = check_password_hash(owner.password_hash if owner else _decoy(), password)
    return owner if owner and ok else None


def too_many_attempts(db) -> bool:
    db.execute(delete(LoginAttempt).where(LoginAttempt.at < now() - WINDOW))
    db.commit()
    count = select(func.count()).select_from(LoginAttempt)
    return (db.scalar(count.where(LoginAttempt.ip == (request.remote_addr or "?"))) >= MAX_PER_IP
            or db.scalar(count) >= MAX_TOTAL)


def start_session(owner):
    session.clear()
    session.permanent = True
    session.update(owner=owner.id, version=owner.session_version, csrf=secrets.token_urlsafe(32))


def current_owner():
    if "owner" not in session:
        return None
    owner = g.db.get(Owner, session["owner"])
    return owner if owner and owner.session_version == session.get("version") else None


def fail(status, message, **extra):
    return jsonify(error=message, **extra), status


def require_owner():
    """Runs before every /api/admin request; see routes/admin.py."""
    if not current_owner():
        return fail(401, "Please log in.")
    if request.method not in ("GET", "HEAD", "OPTIONS"):
        sent = request.headers.get("X-CSRF-Token", "")
        if not hmac.compare_digest(sent.encode(), session.get("csrf", "").encode()) or not sent:
            return fail(403, "Your session needs a refresh. Reload the page and try again.")


def same_origin_only():
    """Reject cross-site writes before any route runs."""
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return None
    origin = request.headers.get("Origin")
    if origin and urlsplit(origin).netloc != request.host:
        return fail(403, "Cross-site requests are not allowed.")


def headers(resp):
    resp.headers.setdefault("Content-Security-Policy",
        "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; "
        "font-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'self'")
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "SAMEORIGIN"
    resp.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    resp.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    if current_app.config["PRODUCTION"]:
        resp.headers["Strict-Transport-Security"] = "max-age=31536000"
    if request.path.startswith(("/api/admin", "/api/auth", "/admin")):
        resp.headers["Cache-Control"] = "no-store"
        resp.headers["X-Robots-Tag"] = "noindex"
    return resp
