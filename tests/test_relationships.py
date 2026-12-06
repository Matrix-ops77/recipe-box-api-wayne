import pytest
from sqlalchemy.exc import IntegrityError
from app.extensions import db
from app.models import Recipe, User


def test_relationships(app):
    with app.app_context():
        user = User(username="owner", email="owner@example.com", password_hash="test-only")
        recipe = Recipe(title="Relationship test", ingredients="water", owner=user)
        db.session.add(recipe)
        db.session.commit()
        assert recipe.owner.id == user.id
        assert recipe in user.recipes


def test_invalid_owner_is_rejected(app):
    with app.app_context():
        recipe = Recipe(title="Invalid owner", ingredients="water", owner_id=999999)
        db.session.add(recipe)
        with pytest.raises(IntegrityError):
            db.session.commit()
        db.session.rollback()
        assert Recipe.query.filter_by(title="Invalid owner").first() is None
