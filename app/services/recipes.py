"""Business rules for recipes.

The service layer decides what should happen. It takes plain values in and
gives plain values back, so it can be called from a script or a test
without an HTTP request in sight.
"""

from ..models import Recipe
from ..extensions import db
from sqlalchemy.exc import IntegrityError


class ValidationError(Exception):
    """The input does not make a valid recipe."""


class NotFoundError(Exception):
    """There is no such recipe."""


class ForbiddenError(Exception):
    """The caller may not touch this recipe."""


def list_recipes_service():
    """Every recipe, oldest id first."""
    return Recipe.query.order_by(Recipe.id).all()


def get_recipe_service(recipe_id):
    """One recipe, or None if there is no such id."""
    return Recipe.query.filter_by(id=recipe_id).first()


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

    new_recipe = Recipe(title=title, ingredients=ingredients,
                        instructions=instructions, is_public=is_public,
                        owner_id=owner_id)
    db.session.add(new_recipe)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise
    return new_recipe


def update_recipe_service(recipe_id, data, current_user):
    if not data:
        raise ValidationError("a JSON body is required")
    recipe = db.session.get(Recipe, recipe_id)
    if recipe is None:
        raise NotFoundError("recipe not found")
    if current_user["role"] != "admin" and (recipe.owner is None or str(recipe.owner.id) != current_user["id"]):
        raise ForbiddenError("you can only edit your own recipes")
    fields = ("title", "ingredients", "instructions", "is_public")
    if not any(key in data for key in fields):
        raise ValidationError("nothing to update")
    for key in fields:
        if key in data:
            value = data[key]
            if key == "is_public":
                value = 1 if value else 0
            setattr(recipe, key, value)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise
    return recipe


def delete_recipe_service(recipe_id, current_user):
    recipe = db.session.get(Recipe, recipe_id)
    if recipe is None:
        raise NotFoundError("recipe not found")
    if current_user["role"] != "admin" and (recipe.owner is None or str(recipe.owner.id) != current_user["id"]):
        raise ForbiddenError("you can only delete your own recipes")
    db.session.delete(recipe)
    db.session.commit()
