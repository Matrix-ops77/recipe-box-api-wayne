"""Business rules for recipes.

The service layer decides what should happen. It takes plain values in and
gives plain values back, so it can be called from a script or a test
without an HTTP request in sight.
"""

from ..data.recipes import (
    delete_recipe_row,
    get_recipe_owner,
    get_recipe_row,
    insert_recipe,
    list_recipes_rows,
    update_recipe_row,
)
from ..db import get_db


class ValidationError(Exception):
    """The input does not make a valid recipe."""


class NotFoundError(Exception):
    """There is no such recipe."""


class ForbiddenError(Exception):
    """The caller may not touch this recipe."""


def list_recipes_service():
    """Every recipe, oldest id first."""
    return list_recipes_rows(get_db())


def get_recipe_service(recipe_id):
    """One recipe, or None if there is no such id."""
    return get_recipe_row(get_db(), recipe_id)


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


def update_recipe_service(recipe_id, data, current_user):
    """Apply an update to a recipe, enforcing the ownership rules."""
    if not data:
        raise ValidationError("a JSON body is required")

    db = get_db()
    existing = get_recipe_owner(db, recipe_id)
    if existing is None:
        raise NotFoundError("recipe not found")

    owner_id = existing["owner_id"]
    if current_user["role"] != "admin" and str(owner_id) != current_user["id"]:
        raise ForbiddenError("you can only edit your own recipes")

    row = update_recipe_row(db, recipe_id, data)
    if row is None:
        if not any(
            key in data
            for key in ("title", "ingredients", "instructions", "is_public")
        ):
            raise ValidationError("nothing to update")
        raise NotFoundError("recipe not found")

    return row


def delete_recipe_service(recipe_id, current_user):
    """Delete a recipe, enforcing the ownership rules."""
    db = get_db()
    existing = get_recipe_owner(db, recipe_id)
    if existing is None:
        raise NotFoundError("recipe not found")

    owner_id = existing["owner_id"]
    if current_user["role"] != "admin" and str(owner_id) != current_user["id"]:
        raise ForbiddenError("you can only delete your own recipes")

    deleted = delete_recipe_row(db, recipe_id)
    if deleted == 0:
        raise NotFoundError("recipe not found")
