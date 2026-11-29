# WSGI entry point for the Recipe Box API.
#
# This file does one job: hand the Flask app object to a WSGI server.
# Gunicorn, uWSGI, and `flask --app wsgi run` all import this module
# and look for a callable named `application` (the WSGI convention) or `app`.
#
# The app itself is defined in app/__init__.py. Nothing else belongs here.

from app import app

# WSGI servers call `application`.
application = app

if __name__ == "__main__":
 # Handy during development.
  app.run(debug=True)
