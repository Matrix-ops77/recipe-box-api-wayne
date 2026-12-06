"""Database access for ratings.

This is the data layer: the only part of the ratings feature that talks to
the ORM. It knows how to write a rating row and how to read the ratings
back for a recipe. It does not know what a valid rating is, and it does
not know anything about HTTP - those decisions belong to the service
layer.
"""

from ..extensions import db
from ..models import Rating


def insert_rating(recipe_id, value):
    """Write one rating row for a recipe and commit it.

    Returns the stored row. The caller has already checked the value.
    """
    row = Rating(recipe_id=recipe_id, value=value)
    db.session.add(row)
    db.session.commit()
    return row


def select_ratings_for_recipe(recipe_id):
    """Every rating for one recipe, oldest id first."""
    return (
        Rating.query.filter_by(recipe_id=recipe_id)
        .order_by(Rating.id)
        .all()
    )
