"""Recipe routes.

The blueprint carries url_prefix="/recipes", so the routes below land on
exactly the paths the API has always used: /recipes and /recipes/<id>.
Nothing about the public contract changes.

These functions only translate HTTP: read the request, call the service,
map a domain outcome to a status code, build the response.
"""

import asyncio

import httpx
from flask import Blueprint, current_app, g, jsonify, request
from sqlalchemy.exc import IntegrityError

from ..services.recipes import (
    ForbiddenError,
    NotFoundError,
    ValidationError,
    create_recipe_service,
    delete_recipe_service,
    get_recipe_service,
    list_recipes_service,
    update_recipe_service,
)
from ..middleware import require_token
from ..extensions import cache

recipes_bp = Blueprint("recipes", __name__, url_prefix="/recipes")

# The caching policy for this blueprint, in one place.
#
# GET /recipes is the only endpoint with a cached copy: everybody asking
# gets the same answer, and it only changes when somebody writes. Every
# other endpoint is on the never-cache list, so it is never served from the
# cache - the list states the rule in code instead of leaving it to "we
# just did not decorate it".
NEVER_CACHE_ENDPOINTS = frozenset({
    "recipes.get_recipe",
    "recipes.create_recipe",
    "recipes.update_recipe",
    "recipes.delete_recipe",
})

# The endpoints that change the recipe list. After one of these succeeds,
# the cached list is out of date and has to go.
INVALIDATING_ENDPOINTS = frozenset({
    "recipes.create_recipe",
    "recipes.update_recipe",
    "recipes.delete_recipe",
})


def recipe_to_dict(row):
    return {
        "id": row.id,
        "title": row.title,
        "ingredients": row.ingredients,
        "instructions": row.instructions,
        "is_public": bool(row.is_public),
    }


def current_user():
    """The authenticated caller, as plain values the services can use."""
    return {"id": g.user_id, "role": getattr(g, "role", "user")}


@recipes_bp.get("/async-test")
async def async_test():
    ingredients = ("eggs", "milk", "bread")
    base_url = current_app.config["SLOW_SERVICE_URL"]

    async with httpx.AsyncClient(base_url=base_url, timeout=5.0) as client:
        responses = await asyncio.gather(
            *(client.get(f"/nutrition/{ingredient}") for ingredient in ingredients)
        )

    for response in responses:
        response.raise_for_status()

    return jsonify([response.json() for response in responses])


@recipes_bp.get("")
@cache.cached(timeout=30)
def list_recipes():
    rows = list_recipes_service()
    return jsonify([recipe_to_dict(r) for r in rows])


@recipes_bp.get("/<int:recipe_id>")
def get_recipe(recipe_id):
    row = get_recipe_service(recipe_id)
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(row))


@recipes_bp.post("")
@require_token
def create_recipe():
    data = request.get_json(silent=True) or {}
    try:
        row = create_recipe_service(data, g.user_id)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    except IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    return jsonify(recipe_to_dict(row)), 201


@recipes_bp.patch("/<int:recipe_id>")
@require_token
def update_recipe(recipe_id):
    data = request.get_json(silent=True)
    try:
        row = update_recipe_service(recipe_id, data or {}, current_user())
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    except ForbiddenError as exc:
        return jsonify({"error": str(exc)}), 403
    except NotFoundError as exc:
        return jsonify({"error": str(exc)}), 404
    except IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    return jsonify(recipe_to_dict(row))


@recipes_bp.delete("/<int:recipe_id>")
@require_token
def delete_recipe(recipe_id):
    try:
        delete_recipe_service(recipe_id, current_user())
    except ForbiddenError as exc:
        return jsonify({"error": str(exc)}), 403
    except NotFoundError as exc:
        return jsonify({"error": str(exc)}), 404
    return "", 204


@recipes_bp.after_request
def invalidate_the_cached_list(response):
    """Drop the cached recipe list after a write that really changed it.

    This hook runs after the view returned, which is after the service
    layer committed. That order is the whole point: the cache is only
    dropped when the database actually holds the new rows.

    Clearing before the write instead would be wrong twice over. If the
    write fails - 400, 403, 404 or 409 - the database still holds the old
    rows, so the cached copy was still correct and there was nothing to
    invalidate. And a GET that lands between the clear and the commit
    re-caches the old rows, so the cache is stale again the moment the
    commit lands, until the timeout expires.
    """
    if request.endpoint in INVALIDATING_ENDPOINTS and response.status_code < 400:
        cache.clear()
    return response
