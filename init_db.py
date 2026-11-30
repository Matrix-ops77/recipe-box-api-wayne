"""Create and seed recipes.db. Run once after cloning: python init_db.py

The schema and the seed data live in app/db.py, so this script and the
test database can never disagree about what the tables look like.
"""

from app import create_app
from app.db import get_db, init_db

app = create_app("development")

with app.app_context():
    existing = get_db().execute("SELECT COUNT(*) FROM recipes").fetchone()[0]

init_db(app)

if existing:
    print(f"recipes.db already has {existing} recipes - nothing to do.")
else:
    print("Created recipes.db and seeded 3 recipes.")
