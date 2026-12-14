"""Configuration for the Recipe Box API.

One class per environment. A value belongs here when it could differ
between environments - a database file, a secret, a debug switch.
Everything else stays in the app package.
"""

import os

from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Load the real values from .env. That file is gitignored and never
# committed. .env.example holds the same keys with dummy values and IS
# committed, so a new clone knows which variables have to be set.
load_dotenv(os.path.join(BASE_DIR, ".env"))

# Fail fast: if the required secret is missing, the app refuses to start
# instead of failing later with a confusing 401 at request time.
if not os.getenv("JWT_SECRET"):
    raise RuntimeError(
        "JWT_SECRET is not set. Copy .env.example to .env and set a value "
        "for JWT_SECRET before starting the app."
    )


class Config:
    """Settings shared by every environment."""

    # Where the SQLite file lives. Override per environment as needed.
    DATABASE = os.getenv("DATABASE_PATH") or os.path.join(BASE_DIR, "recipes.db")

    # Base URL for the deliberately slow nutrition service.
    SLOW_SERVICE_URL = (
        os.getenv("SLOW_SERVICE_URL") or "http://127.0.0.1:5001"
    )

    # The JWT signing key. It is read from the environment so it is never
    # in the repo - create_app() refuses to start if it is missing.
    JWT_SECRET = os.getenv("JWT_SECRET")

    # Caching. SimpleCache keeps the cached list in this process's memory
    # and drops it when the process restarts - fine for local dev.
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 30

    # Rate limiting. The limiter counts requests per client IP and keeps
    # those counters in memory. The headers are turned on so a client can
    # see how many attempts it has left before it gets blocked.
    RATELIMIT_ENABLED = True
    RATELIMIT_HEADERS_ENABLED = True

    TESTING = False
    DEBUG = False


class DevelopmentConfig(Config):
    """Local development: verbose errors."""

    DEBUG = True


class TestingConfig(Config):
    """Tests: a separate database, so a test run never touches dev data."""

    TESTING = True
    DATABASE = os.path.join(BASE_DIR, "test_recipes.db")

    # No caching in the ordinary tests, so a cached response can never
    # decide what a later test sees. The caching behaviour gets its own app
    # with a real cache behind it in tests/test_caching.py.
    CACHE_TYPE = "NullCache"


class ProductionConfig(Config):
    """Production: no debug output."""

    pass


# Environment name -> config class.
CONFIG = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
