"""Configuration for the Recipe Box API.

One class per environment. A value belongs here when it could differ
between environments - a database file, a secret, a debug switch.
Everything else stays in the app package.
"""

import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Config:
    """Settings shared by every environment."""

    # Placeholder for now - real secret loading comes in a later unit.
    JWT_SECRET = "dev-secret-change-me"

    # Where the SQLite file lives.
    DATABASE = os.path.join(BASE_DIR, "recipes.db")

    TESTING = False
    DEBUG = False


class DevelopmentConfig(Config):
    """Local development: verbose errors."""

    DEBUG = True
    # DATABASE stays the same as Config, so no need to repeat it


class TestingConfig(Config):
    """Tests: a separate database, so a test run never touches dev data."""

    TESTING = True
    DATABASE = os.path.join(BASE_DIR, "test_recipes.db")


class ProductionConfig(Config):
    """Production: no debug output."""

    # Same DATABASE as Config (recipes.db), so no override
    # DEBUG stays False from Config
    pass


# Environment name -> config class.
CONFIG = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
