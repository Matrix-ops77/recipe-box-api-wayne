"""Fixtures for the Recipe Box API test suite.

The tests run against a second app instance: the same factory the dev
server uses, but pointed at a throwaway SQLite file that is deleted before
and after the run. The development database is never touched.
"""

import hashlib
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.config import BASE_DIR

DEV_DB = os.path.join(BASE_DIR, "recipes.db")
TEST_DB = os.path.join(BASE_DIR, "test_recipes.db")


def _remove(path):
    if os.path.exists(path):
        os.remove(path)


def _digest(path):
    """A fingerprint of a file's contents, or None if it does not exist."""
    if not os.path.exists(path):
        return None
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


@pytest.fixture(scope="session", autouse=True)
def dev_database_untouched():
    """Fail the whole run if any test touched the development database."""
    before = _digest(DEV_DB)
    yield
    after = _digest(DEV_DB)
    assert after == before, "the development database was modified by the test run"


@pytest.fixture
def app():
    """A fresh testing app, with a throwaway database of its own."""
    _remove(TEST_DB)
    application = create_app("testing")
    yield application
    _remove(TEST_DB)


@pytest.fixture
def client(app):
    """A test client that talks to the real routes over HTTP semantics."""
    return app.test_client()


@pytest.fixture
def registered(client):
    """Register a user and return (username, password, auth headers)."""
    username = "tester"
    password = "pw12345"
    response = client.post(
        "/register",
        json={
            "username": username,
            "email": username + "@example.com",
            "password": password,
        },
    )
    assert response.status_code == 201
    login = client.post("/login", json={"username": username, "password": password})
    assert login.status_code == 200
    return username, password, {"Authorization": "Bearer " + login.get_json()["token"]}
