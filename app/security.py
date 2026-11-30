"""Authentication helpers for the request boundary.

These check the incoming request - is there a valid bearer token? - and
put the caller's identity where the rest of the app can find it. Business
rules about who may edit what live in the service layer.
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
