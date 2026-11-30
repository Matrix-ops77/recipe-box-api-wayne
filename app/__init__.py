"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

import os
import sqlite3
from datetime import datetime, timedelta, timezone
from functools import wraps

import jwt
from flask import Flask, current_app, g, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash

from .config import CONFIG, DevelopmentConfig


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
    }


def require_token(view):
    @wraps(view)
    def protected(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        parts = header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer" or not current_app.config["JWT_SECRET"]:
            return jsonify({"error": "missing or invalid token"}), 401
        try:
            claims = jwt.decode(parts[1], current_app.config["JWT_SECRET"], algorithms=["HS256"], options={"require": ["sub", "exp"]})
            g.user_id = claims["sub"]
            g.role = claims.get("role", "user")
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "token expired, please log in again"}), 401
        except jwt.PyJWTError:
            return jsonify({"error": "missing or invalid token"}), 401
        return view(*args, **kwargs)
    return protected


def enforce_owner_or_admin(owner_id):
    is_owner = owner_id is not None and str(owner_id) == g.user_id
    is_admin = getattr(g, "role", "user") == "admin"

    if not (is_owner or is_admin):
        return jsonify({"error": "forbidden"}), 403
    return None


def create_app(config_name=None):
    """Build and return the Recipe Box API application.

    Each call creates an independent app with its own configuration, so a
    test can ask for a different database or secret than development does.

    config_name picks the environment: "development" (the default),
    "testing", or "production". It can also be a config class, or a dict of
    overrides applied on top of the development defaults.
    """
    app = Flask(__name__)

    if config_name is None:
        config_name = os.getenv("APP_ENV", "development")

    if isinstance(config_name, str):
        app.config.from_object(CONFIG.get(config_name, DevelopmentConfig))
    elif isinstance(config_name, dict):
        app.config.from_object(DevelopmentConfig)
        app.config.update(config_name)
    else:
        app.config.from_object(config_name)

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

    @app.get("/recipes")
    def list_recipes():
        rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
        return jsonify([recipe_to_dict(r) for r in rows])

    @app.get("/recipes/<int:recipe_id>")
    def get_recipe(recipe_id):
        row = get_db().execute(
            "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
        ).fetchone()
        if row is None:
            return jsonify({"error": "recipe not found"}), 404
        return jsonify(recipe_to_dict(row))

    @app.post("/recipes")
    @require_token
    def create_recipe():
        data = request.get_json(silent=True)
        if not data or not data.get("title") or not data.get("ingredients"):
            return jsonify({"error": "title and ingredients are required"}), 400
        db = get_db()
        try:
            cur = db.execute(
                "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
                " VALUES (?, ?, ?, ?, ?)",
                (
                    data["title"],
                    data["ingredients"],
                    data.get("instructions", ""),
                    1 if data.get("is_public", True) else 0,
                    g.user_id,
                ),
            )
            db.commit()
        except sqlite3.IntegrityError:
            return jsonify({"error": "a recipe with that title already exists"}), 409
        row = db.execute(
            "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
        ).fetchone()
        return jsonify(recipe_to_dict(row)), 201

    @app.patch("/recipes/<int:recipe_id>")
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

    @app.delete("/recipes/<int:recipe_id>")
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

    @app.post("/register")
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

    @app.post("/login")
    def login():
        data = request.get_json(silent=True) or {}

        username = data.get("username")
        password = data.get("password")

        # Bad request if we don't even send both fields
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
        if not current_app.config["JWT_SECRET"]:
            return jsonify({"error": "JWT secret is not configured"}), 500
        payload = {"sub": str(row["id"]), "role": row["role"], "exp": datetime.now(timezone.utc) + timedelta(hours=1)}
        token = jwt.encode(payload, current_app.config["JWT_SECRET"], algorithm="HS256")
        return jsonify({"id": row["id"], "username": row["username"], "role": row["role"], "token": token}), 200

    return app
