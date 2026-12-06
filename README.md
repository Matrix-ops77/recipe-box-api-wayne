# Recipe Box API

Wayne's Maestro BE105 project: Flask, SQLite, SQLAlchemy ORM, JWT authentication, and recipe CRUD.

## Quick start

Python 3.12 is the recommended workspace environment. From the project root:

~~~bash
python3.12 -m venv .venv312
source .venv312/bin/activate
python -m pip install -r requirements-dev.txt
~~~

If .env does not exist, copy .env.example to .env and set your own JWT_SECRET. Never commit .env or a real token.

~~~bash
python init_db.py
python -m flask --app app:create_app run --no-reload
~~~

Local API: http://127.0.0.1:5000

## Test without touching development data

~~~bash
.venv312/bin/python -m pytest -q
~~~

The test suite uses a disposable test database and verifies the development database is unchanged. Do not run multiple test suites at the same time: their test file is shared.

In VS Code, open the Testing panel or use Command Palette > Tasks: Run Task > Recipe Box: Run tests. Use Recipe Box: Start API to run Flask, or F5 and Recipe Box: Debug Flask to debug.

## API endpoints

| Method | Path | Success | Common errors |
|---|---|---|---|
| POST | /register | 201 | 400, 409 |
| POST | /login | 200 | 400, 401 |
| GET | /recipes | 200 | |
| GET | /recipes/<id> | 200 | 404 |
| POST | /recipes | 201 | 400, 401, 409 |
| PATCH | /recipes/<id> | 200 | 400, 401, 403, 404, 409 |
| DELETE | /recipes/<id> | 204 | 401, 403, 404 |

Recipe writes require a Bearer JWT from /login. Update and delete also require the owner or admin role. Read endpoints currently return all recipes, including those marked private; visibility enforcement remains a separate coursework concern. Do not expose this learning project publicly as-is.

## Project map

- app/__init__.py: application factory and per-environment configuration.
- app/config.py: local, testing and production settings.
- app/extensions.py: shared SQLAlchemy object.
- app/models.py: User and Recipe model classes.
- app/bootstrap.py: create tables and seed starter recipes when empty.
- app/routes/: HTTP requests and JSON responses.
- app/services/: validation, queries, ownership checks and ORM session writes.
- app/middleware.py: JWT validation.
- tests/: automated API and database-isolation tests.

## Study reminders

.all() returns a list; .first() or session.get() returns one object or None. Use session.add(), session.delete(), commit(), and rollback() to manage writes. Preserve the API response contract during refactors.
