"""Create and seed the development database using ORM models."""
from app import create_app
from app.bootstrap import init_db
from app.models import Recipe
from app.extensions import db

app = create_app("development")
with app.app_context():
    db.create_all()
    existing = Recipe.query.count()
init_db(app)
if existing:
    print(f"recipes.db already has {existing} recipes - nothing to do.")
else:
    print("Created recipes.db and seeded 3 recipes.")
