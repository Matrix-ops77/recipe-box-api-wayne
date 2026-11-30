"""Data access for users.

Only the database lives here. No request, no JSON, no decisions about what
should happen - just the SQL and the round trip.
"""


def insert_user(db, username, email, password_hash):
    """Insert one user row and return the stored row.

    Returns a sqlite3.Row without the password hash. A uniqueness violation
    is left to bubble up.
    """
    cur = db.execute(
        "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
        (username, email, password_hash),
    )
    db.commit()
    return db.execute(
        "SELECT id, username, email, role FROM users WHERE id = ?", (cur.lastrowid,)
    ).fetchone()


def get_user_by_username(db, username):
    """Return the user row with this username, or None.

    Includes the password hash, because the service layer needs it to check
    the password. It never leaves this package.
    """
    return db.execute(
        "SELECT id, username, email, password_hash, role FROM users WHERE username = ?",
        (username,),
    ).fetchone()


def get_user_by_id(db, user_id):
    """Return the user row with this id, or None."""
    return db.execute(
        "SELECT id, username, email, role FROM users WHERE id = ?", (user_id,)
    ).fetchone()
