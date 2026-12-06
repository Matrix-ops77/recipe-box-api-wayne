"""The cache, exercised end to end.

The regular test app runs with caching switched off (NullCache) so the
other tests cannot depend on each other's order. The caching behaviour
needs a real cache behind it, so it gets an app of its own with a
SimpleCache and a throwaway database.
"""

import os

import pytest

from app import create_app
from app.config import BASE_DIR, TestingConfig
from app.extensions import db
from app.models import Recipe
from app.routes.recipes import NEVER_CACHE_ENDPOINTS

CACHED_TEST_DB = os.path.join(BASE_DIR, "test_recipes_cached.db")


class CachedTestingConfig(TestingConfig):
    """The normal test app, but with caching actually switched on."""

    DATABASE = CACHED_TEST_DB
    CACHE_TYPE = "SimpleCache"
    CACHE_DEFAULT_TIMEOUT = 30


def _remove(path):
    if os.path.exists(path):
        os.remove(path)


@pytest.fixture
def cached_app():
    """A test app with a real cache, on a throwaway database of its own."""
    _remove(CACHED_TEST_DB)
    application = create_app(CachedTestingConfig)
    yield application
    _remove(CACHED_TEST_DB)


@pytest.fixture
def cached_client(cached_app):
    """A test client that talks to the cached routes over HTTP semantics."""
    return cached_app.test_client()


@pytest.fixture
def cached_user(cached_client):
    """Register a user and return the auth headers for that user."""
    username = "cachetester"
    registered = cached_client.post(
        "/register",
        json={
            "username": username,
            "email": username + "@example.com",
            "password": "pw12345",
        },
    )
    assert registered.status_code == 201
    login = cached_client.post(
        "/login", json={"username": username, "password": "pw12345"}
    )
    assert login.status_code == 200
    return {"Authorization": "Bearer " + login.get_json()["token"]}


def test_list_recipes_is_served_from_the_cache(cached_app, cached_client):
    """Two reads in a row give the same answer, even after the database
    changed behind the route's back."""
    first = cached_client.get("/recipes")
    assert first.status_code == 200
    seeded = len(first.get_json())

    with cached_app.app_context():
        db.session.add(
            Recipe(title="Straight to the database", ingredients="x", is_public=1)
        )
        db.session.commit()

    second = cached_client.get("/recipes")
    assert len(second.get_json()) == seeded, "the second read came from the cache"


def test_never_cache_list_covers_every_endpoint_but_the_list(cached_app):
    """Only GET /recipes may be cached. Every other recipe endpoint has to
    be on the never-cache list, so the policy cannot grow by accident."""
    endpoints = {
        rule.endpoint
        for rule in cached_app.url_map.iter_rules()
        if rule.endpoint.startswith("recipes.")
    }
    assert endpoints - NEVER_CACHE_ENDPOINTS == {"recipes.list_recipes"}


def test_get_recipe_is_never_served_from_the_cache(cached_app, cached_client):
    """GET /recipes/<id> is on the never-cache list, so a change made
    straight in the database shows up immediately."""
    before = cached_client.get("/recipes/2")
    assert before.status_code == 200

    with cached_app.app_context():
        recipe = db.session.get(Recipe, 2)
        recipe.title = "Renamed straight in the database"
        db.session.commit()

    after = cached_client.get("/recipes/2")
    assert after.get_json()["title"] == "Renamed straight in the database"


def test_create_recipe_invalidates_the_cached_list(cached_client, cached_user):
    """A create that succeeds changes the list, so the cached copy goes."""
    before = cached_client.get("/recipes")
    assert len(before.get_json()) == 3

    created = cached_client.post(
        "/recipes",
        json={"title": "Tacos", "ingredients": "shell, beef"},
        headers=cached_user,
    )
    assert created.status_code == 201

    after = cached_client.get("/recipes")
    assert "Tacos" in [recipe["title"] for recipe in after.get_json()]


def test_update_recipe_invalidates_the_cached_list(cached_client, cached_user):
    """An update that succeeds changes the list, so the cached copy goes."""
    created = cached_client.post(
        "/recipes",
        json={"title": "Tacos", "ingredients": "shell, beef"},
        headers=cached_user,
    )
    assert created.status_code == 201
    recipe_id = created.get_json()["id"]

    cached_client.get("/recipes")
    updated = cached_client.patch(
        f"/recipes/{recipe_id}",
        json={"title": "Tacos al pastor"},
        headers=cached_user,
    )
    assert updated.status_code == 200

    after = cached_client.get("/recipes")
    titles = [recipe["title"] for recipe in after.get_json()]
    assert "Tacos al pastor" in titles
    assert "Tacos" not in titles


def test_delete_recipe_invalidates_the_cached_list(cached_client, cached_user):
    """A delete that succeeds changes the list, so the cached copy goes."""
    created = cached_client.post(
        "/recipes",
        json={"title": "Tacos", "ingredients": "shell, beef"},
        headers=cached_user,
    )
    assert created.status_code == 201
    recipe_id = created.get_json()["id"]

    cached_client.get("/recipes")
    deleted = cached_client.delete(f"/recipes/{recipe_id}", headers=cached_user)
    assert deleted.status_code == 204

    after = cached_client.get("/recipes")
    assert recipe_id not in [recipe["id"] for recipe in after.get_json()]


def test_a_failed_write_leaves_the_cache_alone(cached_app, cached_client, cached_user):
    """A 409 changes nothing in the database, so the cached copy is still
    correct and there is nothing to invalidate."""
    cached_client.get("/recipes")

    duplicate = cached_client.post(
        "/recipes",
        json={"title": "Shakshuka", "ingredients": "eggs, tomatoes"},
        headers=cached_user,
    )
    assert duplicate.status_code == 409

    # The cached copy survived the failed write, so it is still hiding the
    # row that was written straight to the database.
    with cached_app.app_context():
        db.session.add(
            Recipe(title="Hidden by the cache", ingredients="x", is_public=1)
        )
        db.session.commit()

    assert len(cached_client.get("/recipes").get_json()) == 3
