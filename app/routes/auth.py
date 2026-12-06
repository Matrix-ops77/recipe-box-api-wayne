"""Auth routes: register and login.

This blueprint has no url_prefix, so these stay at /register and /login.
These functions only translate HTTP: read the request, call the service,
map a domain outcome to a status code, build the response.
"""

from flask import Blueprint, current_app, jsonify, request

from ..extensions import limiter
from ..services.auth import (
    ConflictError,
    InvalidCredentialsError,
    ValidationError,
    authenticate_user_service,
    issue_token,
    register_user_service,
)

auth_bp = Blueprint("auth", __name__)


# Register is limited to 10 per hour. It protects against bots creating
# thousands of fake accounts, and it costs a shared IP - a school lab or an
# office behind one router - the ability to sign up more than 10 people in
# the same hour.
@auth_bp.post("/register")
@limiter.limit("10 per hour")
def register():
    data = request.get_json(silent=True) or {}

    try:
        row = register_user_service(data)
    except ValidationError as exc:
        return jsonify({"error": str(exc)}), 400
    except ConflictError as exc:
        return jsonify({"error": str(exc)}), 409

    return (
        jsonify(
            {
                "id": row.id,
                "username": row.username,
                "email": row.email,
            }
        ),
        201,
    )


# Login is limited to 5 per minute. It protects real accounts from
# password guessing, and it costs a real user the ability to fumble their
# password more than 5 times in a minute - they wait a minute and retry.
@auth_bp.post("/login")
@limiter.limit("5 per minute")
def login():
    data = request.get_json(silent=True) or {}

    username = data.get("username")
    password = data.get("password")

    # Bad request if we do not even send both fields
    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400

    try:
        user = authenticate_user_service(username, password)
    except InvalidCredentialsError as exc:
        return jsonify({"error": str(exc)}), 401

    # Success: establish and return authenticated identity.
    # No password, no password_hash in response.
    secret = current_app.config["JWT_SECRET"]
    if not secret:
        return jsonify({"error": "JWT secret is not configured"}), 500
    token = issue_token(user, secret)
    return jsonify({"id": user.id, "username": user.username, "role": user.role, "token": token}), 200
