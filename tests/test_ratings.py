"""Tests for the ratings feature.

The ratings are the new part of the API: one Recipe has many Ratings, the
value has to be a whole number from 1 to 5, and adding a rating is rate
limited so a bot cannot flood one recipe.
"""

import pytest
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Rating, Recipe

RATING_LIMIT = 5


def _rate(client, recipe_id=1, value=4):
    """Post one rating."""
    return client.post(f"/recipes/{recipe_id}/ratings", json={"value": value})


def test_posting_a_rating_creates_one(client):
    """A rating for a real recipe comes back with 201 and the new row."""
    response = _rate(client, 1, 5)

    assert response.status_code == 201
    body = response.get_json()
    assert body["recipe_id"] == 1
    assert body["value"] == 5
    assert body["id"]
    assert body["created_at"]


def test_a_value_out_of_range_is_a_400(client):
    """0, 6 and -1 are all outside one to five."""
    for bad in (0, 6, -1):
        response = client.post("/recipes/1/ratings", json={"value": bad})
        assert response.status_code == 400, bad
        assert "error" in response.get_json()


def test_a_value_that_is_not_a_number_is_a_400(client):
    """A string, a null and a boolean are not whole numbers.

    A boolean is worth calling out: True is an int in Python, so without
    a check for it a JSON true would sneak past the range check and be
    stored as a 1.
    """
    for bad in ("five", None, True):
        response = client.post("/recipes/1/ratings", json={"value": bad})
        assert response.status_code == 400, bad
        assert "error" in response.get_json()


def test_a_request_with_no_body_at_all_is_a_400(client):
    """No JSON is still a bad request, not a crash."""
    response = client.post("/recipes/1/ratings")

    assert response.status_code == 400
    assert "error" in response.get_json()


def test_rating_a_recipe_that_is_not_there_is_a_404(client):
    """You cannot rate a recipe that does not exist, and you cannot read
    the ratings of one either."""
    assert _rate(client, 9999).status_code == 404
    assert client.get("/recipes/9999/ratings").status_code == 404


def test_listing_the_ratings_gives_the_average(client):
    """The GET returns the rows and the average worked out from them."""
    _rate(client, 1, 5)
    _rate(client, 1, 4)

    response = client.get("/recipes/1/ratings")

    assert response.status_code == 200
    body = response.get_json()
    assert body["recipe_id"] == 1
    assert body["count"] == 2
    assert body["average"] == 4.5
    assert [row["value"] for row in body["ratings"]] == [5, 4]


def test_a_recipe_with_no_ratings_has_no_average(client):
    """Nobody has rated it yet, so there is nothing to average."""
    response = client.get("/recipes/2/ratings")

    assert response.status_code == 200
    body = response.get_json()
    assert body["count"] == 0
    assert body["average"] is None
    assert body["ratings"] == []


def test_the_rating_is_saved_against_the_recipe(client, app):
    """The row really is in the database, on the right recipe."""
    _rate(client, 1, 3)

    with app.app_context():
        recipe = db.session.get(Recipe, 1)
        assert len(recipe.ratings) == 1
        assert recipe.ratings[0].value == 3


def test_deleting_a_recipe_takes_its_ratings_with_it(client, app):
    """The relationship has delete-orphan on it, so nothing is left behind."""
    _rate(client, 1, 3)

    with app.app_context():
        recipe = db.session.get(Recipe, 1)
        db.session.delete(recipe)
        db.session.commit()
        assert Rating.query.filter_by(recipe_id=1).count() == 0


def test_the_database_refuses_a_value_outside_one_to_five(app):
    """Even if something writes straight to the database, the CHECK holds."""
    with app.app_context():
        db.session.add(Rating(recipe_id=1, value=9))

        with pytest.raises(IntegrityError):
            db.session.commit()

        db.session.rollback()


def test_the_post_is_rate_limited(client):
    """Five ratings go through, the sixth one is a 429."""
    for _ in range(RATING_LIMIT):
        assert _rate(client).status_code == 201

    assert _rate(client).status_code == 429


def test_the_blocked_rating_carries_the_rate_limit_headers(client):
    """The client is told the limit, what is left, and when it resets."""
    for _ in range(RATING_LIMIT):
        _rate(client)

    blocked = _rate(client)

    assert blocked.status_code == 429
    assert blocked.headers["X-RateLimit-Limit"] == str(RATING_LIMIT)
    assert blocked.headers["X-RateLimit-Remaining"] == "0"
    assert "X-RateLimit-Reset" in blocked.headers
    assert "Retry-After" in blocked.headers


def test_a_rejected_rating_still_counts_against_the_limit(client):
    """The limiter wraps the whole route, so a rating that gets refused
    still uses up one of the five. That is the price of limiting on the
    IP and not on the result: a bad request cannot be used to get free
    attempts."""
    for _ in range(RATING_LIMIT):
        assert client.post("/recipes/1/ratings", json={"value": 99}).status_code == 400

    assert _rate(client).status_code == 429


def test_reading_the_ratings_is_never_rate_limited(client):
    """Reading stays open, even after the write limit is used up."""
    for _ in range(RATING_LIMIT):
        _rate(client)

    for _ in range(20):
        assert client.get("/recipes/1/ratings").status_code == 200


def test_reading_the_ratings_is_never_served_from_the_cache(client, app):
    """The ratings blueprint is never decorated with @cache.cached, so a
    change made straight in the database shows up right away."""
    _rate(client, 1, 3)

    with app.app_context():
        rating = Rating.query.filter_by(recipe_id=1).first()
        rating.value = 5
        db.session.commit()

    body = client.get("/recipes/1/ratings").get_json()

    assert body["ratings"][0]["value"] == 5
    assert body["average"] == 5
