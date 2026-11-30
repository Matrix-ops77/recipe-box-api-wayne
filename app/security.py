"""Authentication and authorization helpers.

These read the active app config through current_app, so they work with
any app the factory builds - development, testing, or production.
"""

from functools import wraps

import jwt
from flask import current_app, g, jsonify, request


def require_token(view):
    """Reject requests that do not carry a valid Bearer token."""
    @wraps(view)
    def protected(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        parts = header.split()
        secret = current_app.config["JWT_SECRET"]
        if len(parts) != 2 or parts[0].lower() != "bearer" or not secret:
            return jsonify({"error": "missing or invalid token"}), 401
        try:
            claims = jwt.decode(parts[1], secret, algorithms=["HS256"], options={"require": ["sub", "exp"]})
            g.user_id = claims["sub"]
            g.role = claims.get("role", "user")
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "token expired, please log in again"}), 401
        except jwt.PyJWTError:
            return jsonify({"error": "missing or invalid token"}), 401
        return view(*args, **kwargs)
    return protected


def enforce_owner_or_admin(owner_id):
    """Return an error response if the caller does not own the resource."""
    is_owner = owner_id is not None and str(owner_id) == g.user_id
    is_admin = getattr(g, "role", "user") == "admin"

    if not (is_owner or is_admin):
        return jsonify({"error": "forbidden"}), 403
    return None
