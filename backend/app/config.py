"""Settings come from environment variables; nothing secret lives in code."""
import os
import secrets
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BACKEND = Path(__file__).resolve().parent.parent
INSTANCE = BACKEND / "instance"
DIST = BACKEND.parent / "frontend" / "dist"


def _dev_secret() -> str:
    """A random per-machine key, so development never runs on a known secret."""
    INSTANCE.mkdir(exist_ok=True)
    path = INSTANCE / "dev_secret_key"
    if not path.exists():
        path.write_text(secrets.token_hex(32))
        path.chmod(0o600)
    return path.read_text().strip()


def database_url(raw: str | None) -> str:
    if not raw:
        INSTANCE.mkdir(exist_ok=True)
        return f"sqlite:///{INSTANCE / 'portfolio.db'}"
    for prefix in ("postgres://", "postgresql://"):
        if raw.startswith(prefix):
            return "postgresql+psycopg://" + raw[len(prefix):]
    return raw


def load() -> dict:
    load_dotenv(BACKEND / ".env")
    production = os.getenv("APP_ENV", "development") == "production"
    secret = os.getenv("SECRET_KEY", "")
    if production and len(secret) < 32:
        raise RuntimeError("SECRET_KEY must be set to at least 32 characters in production.")
    return {
        "PRODUCTION": production,
        "SECRET_KEY": secret or _dev_secret(),
        "DATABASE_URL": database_url(os.getenv("DATABASE_URL")),
        "TRUSTED_PROXIES": int(os.getenv("TRUSTED_PROXIES") or 0),
        "DIST": DIST,
        "MAX_CONTENT_LENGTH": 9 * 1024 * 1024,
        "SESSION_COOKIE_NAME": "portfolio_session",
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "SESSION_COOKIE_SECURE": production,
        "PERMANENT_SESSION_LIFETIME": timedelta(hours=12),
    }
