"""Database helpers shared by the whole app.

These live outside create_app so every blueprint can use them without
depending on one particular app object. They read the active app config
through current_app.
"""

import sqlite3

from flask import current_app, g

# The one source of truth for the schema. init_db.py at the repo root uses
# this too, so the dev database and the test database can never drift apart.
SCHEMA = """
CREATE TABLE IF NOT EXISTS recipes (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL UNIQUE,
    ingredients TEXT NOT NULL,
    instructions TEXT NOT NULL DEFAULT '',
    is_public INTEGER NOT NULL DEFAULT 1,
    owner_id INTEGER
);
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user'
);
"""

# The starter recipes the app ships with. Same three rows, every time.
SEED_RECIPES = [
    (
        "Shakshuka",
        "eggs, tomatoes, peppers, onion, cumin, paprika",
        "Simmer the sauce, crack in the eggs, cover until just set.",
        1,
    ),
    (
        "Overnight oats",
        "rolled oats, milk, yogurt, chia seeds, honey",
        "Stir everything together and refrigerate overnight.",
        1,
    ),
    (
        "Secret family hot sauce",
        "habaneros, garlic, vinegar, a secret ingredient",
        "If we wrote it down here, it wouldn't be a secret.",
        0,
    ),
]


def get_db():
    """Return the SQLite connection for the current app context."""
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(exception=None):
    """Close the connection when the app context ends."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app):
    """Create the tables for this app's database, and seed the starter recipes.

    Safe to call more than once: every statement is IF NOT EXISTS, and the
    seed only runs when the recipes table is empty. That is what makes it
    safe to call on a fresh test database on every run.
    """
    with app.app_context():
        db = get_db()
        db.executescript(SCHEMA)
        existing = db.execute("SELECT COUNT(*) FROM recipes").fetchone()[0]
        if existing == 0:
            db.executemany(
                "INSERT INTO recipes (title, ingredients, instructions, is_public)"
                " VALUES (?, ?, ?, ?)",
                SEED_RECIPES,
            )
        db.commit()
