"""Auth routes: register and login.

This blueprint has no url_prefix, so these stay at /register and /login.
"""

import sqlite3
from datetime import datetime, timedelta, timezone

import jwt
from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from .db import get_db

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not username or not email or not password:
        return jsonify({"error": "username, email, and password are required"}), 400

    password_hash = generate_password_hash(password, method="pbkdf2:sha256")

    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash),
        )
        db.commit()
    except sqlite3.IntegrityError:
        # assumes UNIQUE(username) or UNIQUE(email) in schema
        return jsonify({"error": "username or email already taken"}), 409

    row = db.execute(
        "SELECT id, username, email FROM users WHERE id = ?", (cur.lastrowid,)
    ).fetchone()

    return (
        jsonify(
            {
                "id": row["id"],
                "username": row["username"],
                "email": row["email"],
            }
        ),
        201,
    )


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}

    username = data.get("username")
    password = data.get("password")

    # Bad request if we do not even send both fields
    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400

    db = get_db()
    # Look up by username; get only the fields we need
    row = db.execute(
        "SELECT id, username, password_hash, role FROM users WHERE username = ?",
        (username,),
    ).fetchone()

    # Generic authentication failure:
    # - if username does not exist
    # - OR password does not match the stored hash
    if row is None or not check_password_hash(row["password_hash"], password):
        return jsonify({"error": "invalid credentials"}), 401

    # Success: establish and return authenticated identity.
    # No password, no password_hash in response.
    secret = current_app.config["JWT_SECRET"]
    if not secret:
        return jsonify({"error": "JWT secret is not configured"}), 500
    payload = {"sub": str(row["id"]), "role": row["role"], "exp": datetime.now(timezone.utc) + timedelta(hours=1)}
    token = jwt.encode(payload, secret, algorithm="HS256")
    return jsonify({"id": row["id"], "username": row["username"], "role": row["role"], "token": token}), 200
