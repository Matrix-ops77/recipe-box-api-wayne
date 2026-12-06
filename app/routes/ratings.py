"""Rating routes.

The blueprint carries url_prefix="/recipes", so these routes land on
/recipes/<id>/ratings - right next to the recipe routes, but in their own
blueprint, because ratings are their own feature.

These functions only translate HTTP: read the request, call the service,
map a domain outcome to a status code, build the response.
"""

from flask import Blueprint, jsonify, request

from ..extensions import limiter
from ..services.ratings import (
    NotFoundError,
    ValidationError,
    create_rating_service,
    list_ratings_service,
)

ratings_bp = Blueprint("ratings", __name__, url_prefix="/recipes")


def rating_to_dict(row):
    """One rating row as the JSON the API hands out."""
    return {
        "id": row.id,
        "recipe_id": row.recipe_id,
        "value": row.value,
        "created_at": row.created_at.isoformat() if row.created_at else None,
    }


@ratings_bp.get("/<int:recipe_id>/ratings")
def list_ratings(recipe_id):
    try:
        rows, average = list_ratings_service(recipe_id)
    except NotFoundError as exc:
        return jsonify({"error": str(exc)}), 404
    return jsonify(
        {
            "recipe_id": recipe_id,
            "count": len(rows),
            "average": average,
            "ratings": [rating_to_dict(row) for row in rows],
        }
    )


# Adding a rating is limited to 5 per minute. It protects the ratings from
# spam, because the ratings are anonymous and there is no token to check,
# so this limit is the only thing between a bot and thousands of rows
# dumped into one recipe. It costs a shared IP - a school lab or an office
# behind one router - one counter between everybody there, so if people
# are rating at the same time one of them gets a 429 and has to wait a few
# seconds and try again. Rating is a rare action, so that is a small
# price. The GET is not limited, because reading is not what we are
# protecting.
@ratings_bp.post("/<int:recipe_id>/ratings")
@limiter.limit("5 per minute")
def create_rating(recipe_id):
    data = request.get_json(silent=True) or {}
    try:
        row = create_rating_service(recipe_id, data)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    except NotFoundError as exc:
        return jsonify({"error": str(exc)}), 404
    return jsonify(rating_to_dict(row)), 201
