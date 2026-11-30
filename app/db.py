"""Database helpers shared by the whole app.

These live outside create_app so every blueprint can use them without
depending on one particular app object. They read the active app config
through current_app.
"""

import sqlite3

from flask import current_app, g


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
