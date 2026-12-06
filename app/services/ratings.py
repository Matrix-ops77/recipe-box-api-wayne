"""Business rules for ratings.

Plain values in, plain values out - no request, no jsonify, no status
codes. The routes decide what the response looks like; this module decides
what is true.

The rules that live here:

- the recipe has to exist, otherwise a rating has nothing to hang on
- the value has to be a whole number from 1 to 5
- the average is worked out from the rows every time it is asked for, so
  it can never go stale
"""

from ..data.ratings import insert_rating, select_ratings_for_recipe
from ..data.recipes import select_recipe_by_id
from .recipes import NotFoundError, ValidationError


def create_rating_service(recipe_id, data):
    """Check the payload and store one rating for a recipe.

    Returns the stored row. Raises NotFoundError when there is no such
    recipe, and ValidationError when the value is missing or is not a
    whole number from 1 to 5.
    """
    if select_recipe_by_id(recipe_id) is None:
        raise NotFoundError("recipe not found")

    value = data.get("value")

    # True and False are ints in Python, so a JSON true would sneak past
    # a plain 1 <= value <= 5 check and get stored as a 1.
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValidationError("value must be a whole number from 1 to 5")

    if value < 1 or value > 5:
        raise ValidationError("value must be between 1 and 5")

    return insert_rating(recipe_id, value)


def list_ratings_service(recipe_id):
    """The ratings for one recipe, and the average star value.

    Returns a (rows, average) pair. The average is None when nobody has
    rated the recipe yet, because there is nothing to average yet.
    Raises NotFoundError when there is no such recipe.
    """
    if select_recipe_by_id(recipe_id) is None:
        raise NotFoundError("recipe not found")

    rows = select_ratings_for_recipe(recipe_id)
    values = [row.value for row in rows]
    average = round(sum(values) / len(values), 2) if values else None
    return rows, average
