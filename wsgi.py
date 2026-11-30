# WSGI entry point for the Recipe Box API.
#
# This file does exactly one job: hand the Flask app object to a WSGI server.
# Gunicorn, uWSGI, and `flask --app wsgi run` all import this module and look
# for a callable named `application` (the WSGI convention) or `app`.
#
# The app itself is built by the factory in app/__init__.py, so this file
# never touches config, routes, or the database directly.

from app import create_app

# WSGI servers call `application`.
application = create_app()

# Also expose `app`, which is what `flask --app wsgi run` looks for.
app = application

if __name__ == "__main__":
    # Handy during development.
    app.run(debug=True)
