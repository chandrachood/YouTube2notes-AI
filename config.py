import os
import secrets
from datetime import timedelta

from dotenv import load_dotenv

load_dotenv()

PLACEHOLDER_SECRET_KEYS = {
    "",
    "change_this_to_a_secure_random_string",
    "dev-key-please-change-in-prod",
}


def env_bool(name, default=False):
    value = os.environ.get(name, str(default))
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Config:
    """Application configuration with secure production defaults."""

    APP_ENV = os.environ.get("APP_ENV", "development").strip().lower()
    DEBUG = env_bool("FLASK_DEBUG", False)
    TESTING = env_bool("FLASK_TESTING", False)
    IS_PRODUCTION = APP_ENV == "production"

    _configured_secret = (os.environ.get("SECRET_KEY") or "").strip()
    if _configured_secret in PLACEHOLDER_SECRET_KEYS:
        if IS_PRODUCTION:
            raise RuntimeError(
                "SECRET_KEY must be a strong random value when APP_ENV=production."
            )
        SECRET_KEY = secrets.token_urlsafe(32)
    else:
        SECRET_KEY = _configured_secret

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = IS_PRODUCTION
    PERMANENT_SESSION_LIFETIME = timedelta(hours=12)
    WTF_CSRF_TIME_LIMIT = 3600
    MAX_CONTENT_LENGTH = int(os.environ.get("MAX_CONTENT_LENGTH", 10 * 1024 * 1024))
    PREFERRED_URL_SCHEME = "https" if IS_PRODUCTION else "http"
