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


def list_recipes_rows(db):
    """Return every recipe row, oldest id first."""
    return db.execute("SELECT * FROM recipes ORDER BY id").fetchall()


def get_recipe_row(db, recipe_id):
    """Return one recipe row, or None if there is no such id."""
    return db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()


def get_recipe_owner(db, recipe_id):
    """Return the owner row for a recipe, or None if there is no such id."""
    return db.execute(
        "SELECT owner_id FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()


def update_recipe_row(db, recipe_id, updates):
    """Apply the given changes and return the updated row.

    Returns None when there was nothing to update, or when the UPDATE
    matched no rows.
    """
    fields, values = [], []
    for column in ("title", "ingredients", "instructions"):
        if column in updates:
            fields.append(f"{column} = ?")
            values.append(updates[column])
    if "is_public" in updates:
        fields.append("is_public = ?")
        values.append(1 if updates["is_public"] else 0)
    if not fields:
        return None
    values.append(recipe_id)
    cur = db.execute(
        f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?", values
    )
    db.commit()
    if cur.rowcount == 0:
        return None
    return db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()


def delete_recipe_row(db, recipe_id):
    """Delete a recipe. Returns the number of rows removed."""
    cur = db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()
    return cur.rowcount
