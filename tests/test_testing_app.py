"""The testing app is a second instance with its own throwaway database."""

import os

from app.config import DevelopmentConfig
from conftest import DEV_DB, TEST_DB


def test_testing_app_uses_a_different_database(app):
    assert os.path.abspath(app.config["DATABASE"]) != os.path.abspath(DevelopmentConfig.DATABASE)
    assert os.path.abspath(app.config["DATABASE"]) == os.path.abspath(TEST_DB)


def test_testing_app_is_marked_as_testing(app):
    assert app.config["TESTING"] is True


def test_init_db_created_the_tables(app):
    with app.app_context():
        from app.db import get_db

        names = {
            row["name"]
            for row in get_db().execute("SELECT name FROM sqlite_master WHERE type = 'table'")
        }
    assert "recipes" in names
    assert "users" in names


def test_test_database_is_seeded_with_three_recipes(client):
    response = client.get("/recipes")
    assert response.status_code == 200
    assert len(response.get_json()) == 3


def test_test_database_is_its_own_file(app):
    assert os.path.exists(app.config["DATABASE"])
    assert not os.path.samefile(app.config["DATABASE"], DEV_DB)
