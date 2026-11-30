"""Recipe routes.

The blueprint carries url_prefix="/recipes", so the routes below ("/" and
"/<int:recipe_id>") land on exactly the paths the API has always used:
/recipes and /recipes/<id>. Nothing about the public contract changes.
"""

import sqlite3

from flask import Blueprint, g, jsonify, request

from .db import get_db
from .recipes_service import ValidationError, create_recipe_service
from .security import enforce_owner_or_admin, require_token

recipes_bp = Blueprint("recipes", __name__, url_prefix="/recipes")


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
    }


@recipes_bp.get("")
def list_recipes():
    rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
    return jsonify([recipe_to_dict(r) for r in rows])


@recipes_bp.get("/<int:recipe_id>")
def get_recipe(recipe_id):
    row = get_db().execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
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
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400
    db = get_db()
    existing = db.execute(
        "SELECT owner_id FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if existing is None:
        return jsonify({"error": "recipe not found"}), 404

    owner_id = existing["owner_id"]
    forbidden = enforce_owner_or_admin(owner_id)
    if forbidden is not None:
        return forbidden

    fields, values = [], []
    for column in ("title", "ingredients", "instructions"):
        if column in data:
            fields.append(f"{column} = ?")
            values.append(data[column])
    if "is_public" in data:
        fields.append("is_public = ?")
        values.append(1 if data["is_public"] else 0)
    if not fields:
        return jsonify({"error": "nothing to update"}), 400
    values.append(recipe_id)
    try:
        cur = db.execute(
            f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?", values
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    if cur.rowcount == 0:
        return jsonify({"error": "recipe not found"}), 404
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    return jsonify(recipe_to_dict(row))


@recipes_bp.delete("/<int:recipe_id>")
@require_token
def delete_recipe(recipe_id):
    db = get_db()
    existing = db.execute(
        "SELECT owner_id FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()

    if existing is None:
        return jsonify({"error": "recipe not found"}), 404

    owner_id = existing["owner_id"]
    forbidden = enforce_owner_or_admin(owner_id)
    if forbidden is not None:
        return forbidden

    cur = db.execute(
        "DELETE FROM recipes WHERE id = ?",
        (recipe_id,),
    )
    db.commit()

    if cur.rowcount == 0:
        return jsonify({"error": "recipe not found"}), 404

    return "", 204
