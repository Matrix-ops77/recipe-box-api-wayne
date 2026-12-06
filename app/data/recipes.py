"""Database access for recipes.

A small data layer so the ratings service can ask "does this recipe
exist?" without reaching into the ORM itself. The recipe service still
does its own queries the way it always has, so nothing about the existing
behaviour changes.
"""

from ..extensions import db
from ..models import Recipe


def select_recipe_by_id(recipe_id):
    """One recipe row, or None when there is no such id."""
    return db.session.get(Recipe, recipe_id)
