"""Business rules for recipes.

The service layer decides what should happen. It takes plain values in and
gives plain values back, so it can be called from a script or a test
without an HTTP request in sight.
"""

from .db import get_db
from .recipes_data import insert_recipe


class ValidationError(Exception):
    """The input does not make a valid recipe."""


def create_recipe_service(data, owner_id):
    """Validate the payload and create the recipe.

    Returns the stored row on success. Raises ValidationError when the
    payload is missing a title or ingredients.
    """
    title = data.get("title")
    ingredients = data.get("ingredients")

    if not title or not ingredients:
        raise ValidationError("title and ingredients are required")

    instructions = data.get("instructions", "")
    is_public = 1 if data.get("is_public", True) else 0

    return insert_recipe(
        get_db(),
        title,
        ingredients,
        instructions,
        is_public,
        owner_id,
    )
