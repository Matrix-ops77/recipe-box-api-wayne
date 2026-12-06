from .extensions import db
from .models import Recipe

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


def init_db(app):
    with app.app_context():
        db.create_all()
        if Recipe.query.count() == 0:
            for title, ingredients, instructions, is_public in SEED_RECIPES:
                db.session.add(Recipe(title=title, ingredients=ingredients,
                                      instructions=instructions, is_public=is_public))
            db.session.commit()
