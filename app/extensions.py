import sqlite3

from flask_caching import Cache
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from sqlalchemy import event
from sqlalchemy.engine import Engine

db = SQLAlchemy()
migrate = Migrate()
# The cache object: one shared cache for the whole app.
cache = Cache()
# The rate limiter object: one shared limiter for the whole app. It keeps
# a counter per client (here: per IP address) and stores those counters
# in memory, which is fine for local work.
limiter = Limiter(
    key_func=get_remote_address,
    storage_uri="memory://",
)


@event.listens_for(Engine, "connect")
def enable_sqlite_foreign_keys(connection, connection_record):
    if isinstance(connection, sqlite3.Connection):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()
