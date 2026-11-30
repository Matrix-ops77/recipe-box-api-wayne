"""Recipe routes.

The blueprint carries url_prefix="/recipes", so the routes below land on
exactly the paths the API has always used: /recipes and /recipes/<id>.
Nothing about the public contract changes.

These functions only translate HTTP: read the request, call the service,
map a domain outcome to a status code, build the response.
"""

import sqlite3

from flask import Blueprint, g, jsonify, request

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

recipes_bp = Blueprint("recipes", __name__, url_prefix="/recipes")


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
    }


def current_user():
    """The authenticated caller, as plain values the services can use."""
    return {"id": g.user_id, "role": getattr(g, "role", "user")}


@recipes_bp.get("")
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
    except sqlite3.IntegrityError:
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
    except sqlite3.IntegrityError:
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
