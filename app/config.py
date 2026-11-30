"""Configuration for the Recipe Box API.

One class per environment. A value belongs here when it could differ
between environments - a database file, a secret, a debug switch.
Everything else stays in the app package.

The environment is picked by the APP_ENV variable, so the same code runs
in development, testing, and production with no edits to it.
"""

import os

from dotenv import load_dotenv

# The project root - one level above the app/ package.
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Load .env before reading any value out of it.
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    """Settings shared by every environment."""

    # The key used to sign JWTs. It comes from the environment so it never
    # lives in the repo, and each environment can point at a different value.
    JWT_SECRET = os.getenv("JWT_SECRET")

    # Where the SQLite file lives.
    DATABASE = os.path.join(BASE_DIR, "recipes.db")

    TESTING = False
    DEBUG = False


class DevelopmentConfig(Config):
    """Local development: verbose errors, the dev database."""

    DEBUG = True
    DATABASE = os.path.join(BASE_DIR, "recipes.db")


class TestingConfig(Config):
    """Tests: a separate database, so a test run never touches dev data."""

    TESTING = True
    DATABASE = os.path.join(BASE_DIR, "test_recipes.db")


class ProductionConfig(Config):
    """Production: no debug output, and the database path comes from the env."""

    DEBUG = False
    DATABASE = os.getenv("DATABASE_PATH") or os.path.join(BASE_DIR, "recipes.db")


# Environment name -> config class.
CONFIG = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
