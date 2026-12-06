"""Business rules for accounts and tokens.

Plain values in, plain values out - no request, no jsonify, no status codes.
The routes decide what the response looks like; this module decides what is
true.
"""

from sqlalchemy.exc import IntegrityError
from datetime import datetime, timedelta, timezone

import jwt
from werkzeug.security import check_password_hash, generate_password_hash

from ..models import User
from ..extensions import db


class ValidationError(Exception):
    """The input does not make a valid account."""


class ConflictError(Exception):
    """That username or email is already taken."""


class InvalidCredentialsError(Exception):
    """The username and password do not match."""


def register_user_service(data):
    """Create an account from a payload.

    Returns the stored user row. Raises ValidationError when a field is
    missing and ConflictError when the username or email is already taken.
    """
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not username or not email or not password:
        raise ValidationError("username, email, and password are required")

    password_hash = generate_password_hash(password, method="pbkdf2:sha256")

    user = User(username=username, email=email, password_hash=password_hash)
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise ConflictError("username or email already taken")
    return user


def authenticate_user_service(username, password):
    """Return the user row for these credentials.

    Raises InvalidCredentialsError when the username does not exist or the
    password does not match. The message is the same either way, so the
    response never reveals which usernames are real.
    """
    if not username or not password:
        raise InvalidCredentialsError("invalid credentials")

    row = User.query.filter_by(username=username).first()
    if row is None or not check_password_hash(row.password_hash, password):
        raise InvalidCredentialsError("invalid credentials")

    return row


def issue_token(user_row, secret):
    """Build the signed JWT for a user.

    The secret is passed in rather than read from the app config, so this
    function stays callable from a script.
    """
    payload = {
        "sub": str(user_row.id),
        "role": user_row.role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    return jwt.encode(payload, secret, algorithm="HS256")
