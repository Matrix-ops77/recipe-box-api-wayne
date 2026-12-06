from datetime import datetime, timezone

from .extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String, nullable=False, unique=True)
    email = db.Column(db.String, nullable=False, unique=True)
    password_hash = db.Column(db.String, nullable=False)
    role = db.Column(db.String, nullable=False, default="user")
    recipes = db.relationship("Recipe", back_populates="owner")


class Recipe(db.Model):
    __tablename__ = "recipes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False, unique=True)
    ingredients = db.Column(db.Text, nullable=False)
    instructions = db.Column(db.Text, nullable=False, default="")
    is_public = db.Column(db.Integer, nullable=False, default=1)
    prep_time_minutes = db.Column(db.Integer, nullable=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    owner = db.relationship("User", back_populates="recipes")
    # One recipe has many ratings. The rating rows carry the recipe_id
    # foreign key, and this is the other side of that same relationship.
    # delete-orphan means deleting a recipe also deletes its ratings, so
    # the database never keeps a rating pointing at a recipe that is gone.
    ratings = db.relationship(
        "Rating",
        back_populates="recipe",
        cascade="all, delete-orphan",
    )


class Rating(db.Model):
    """One star rating of one recipe.

    A rating belongs to a recipe: recipe_id is the foreign key that points
    back at recipes.id. There is no user_id, so the ratings are anonymous
    and this feature has exactly one relationship - Recipe has many
    Ratings.
    """

    __tablename__ = "ratings"
    __table_args__ = (
        # The database itself refuses a value outside 1-5, so even a write
        # that skips the service layer cannot store a bad rating.
        db.CheckConstraint(
            "value >= 1 AND value <= 5",
            name="rating_value_between_1_and_5",
        ),
    )

    id = db.Column(db.Integer, primary_key=True)
    recipe_id = db.Column(db.Integer, db.ForeignKey("recipes.id"), nullable=False)
    value = db.Column(db.Integer, nullable=False)
    # UTC, stored without an offset because SQLite has no timezone type.
    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
    )
    recipe = db.relationship("Recipe", back_populates="ratings")
