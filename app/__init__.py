"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.

The app is built by a factory (create_app) and the routes live in
blueprints: auth for register and login, recipes for the recipes, and
ratings for the star ratings people leave on a recipe.
"""

from flask import Flask, jsonify

from .config import CONFIG, DevelopmentConfig
from .bootstrap import init_db
from .extensions import cache, db, limiter, migrate
from .routes.auth import auth_bp
from .routes.async_views import async_views_bp
from .routes.ratings import ratings_bp
from .routes.recipes import recipes_bp


def create_app(config_name="development"):
    """Build and return the Recipe Box API application.

    Each call creates an independent app with its own configuration, so a
    test can ask for a different database or secret than development does.

    config_name picks the environment: "development" (the default),
    "testing", or "production". It can also be a config class, or a dict of
    overrides applied on top of the development defaults.
    """
    app = Flask(__name__)

    if isinstance(config_name, str):
        app.config.from_object(CONFIG.get(config_name, DevelopmentConfig))
    elif isinstance(config_name, dict):
        app.config.from_object(DevelopmentConfig)
        app.config.update(config_name)
    else:
        app.config.from_object(config_name)

    database_path = app.config.get("DATABASE")
    if database_path:
        app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{database_path}"

    db.init_app(app)
    migrate.init_app(app, db)
    cache.init_app(app)
    limiter.init_app(app)

    # A test app is thrown away after the run, so it gets a database that is
    # created and seeded for it. The development database is never touched.
    if app.config.get("TESTING"):
        init_db(app)

    # Blueprints. The recipes blueprint carries url_prefix="/recipes", so its
    # routes land on exactly the paths the API has always used. The ratings
    # blueprint carries the same prefix, so its routes land on
    # /recipes/<id>/ratings.
    app.register_blueprint(auth_bp)
    app.register_blueprint(recipes_bp)
    app.register_blueprint(ratings_bp)
    app.register_blueprint(async_views_bp)

    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

    return app
