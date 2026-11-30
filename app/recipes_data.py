"""Data access for recipes.

Only the database lives here. No request, no JSON, no decisions about what
should happen - just the SQL and the round trip.
"""


def insert_recipe(db, title, ingredients, instructions, is_public, owner_id):
    """Insert one recipe row and return the stored row.

    Returns a sqlite3.Row, not JSON - turning it into a response is the
    route layer's job. A uniqueness violation is left to bubble up.
    """
    cur = db.execute(
        "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
        " VALUES (?, ?, ?, ?, ?)",
        (title, ingredients, instructions, is_public, owner_id),
    )
    db.commit()
    return db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
