"""Tests for the rate limits on the auth endpoints.

The limiter counts requests per client IP. Every request in the test suite
comes from the same fake client (127.0.0.1), and each test gets a fresh
app - and a fresh counter - so a test can hammer an endpoint and see
exactly where the limit kicks in.
"""

LOGIN_LIMIT = 5
REGISTER_LIMIT = 10


def _login(client, username="nobody", password="wrong"):
    """One login attempt with a password that will not match."""
    return client.post("/login", json={"username": username, "password": password})


def _register(client, index):
    """One register attempt with a username nobody else has."""
    return client.post(
        "/register",
        json={
            "username": f"probe{index}",
            "email": f"probe{index}@example.com",
            "password": "pw12345",
        },
    )


def test_login_allows_five_attempts_and_blocks_the_sixth(client):
    """Five wrong passwords are answered, the sixth one is a 429."""
    for _ in range(LOGIN_LIMIT):
        assert _login(client).status_code == 401

    assert _login(client).status_code == 429


def test_the_blocked_login_carries_the_rate_limit_headers(client):
    """The client is told the limit, what is left, and when it resets."""
    for _ in range(LOGIN_LIMIT):
        _login(client)

    blocked = _login(client)

    assert blocked.status_code == 429
    assert blocked.headers["X-RateLimit-Limit"] == str(LOGIN_LIMIT)
    assert blocked.headers["X-RateLimit-Remaining"] == "0"
    assert "X-RateLimit-Reset" in blocked.headers
    assert "Retry-After" in blocked.headers


def test_register_allows_ten_signups_and_blocks_the_eleventh(client):
    """Ten accounts can be made, the eleventh one is a 429."""
    for index in range(REGISTER_LIMIT):
        assert _register(client, index).status_code == 201

    assert _register(client, REGISTER_LIMIT).status_code == 429


def test_reading_recipes_is_never_rate_limited(client):
    """The read endpoints stay open, even after the auth limits are used up."""
    for _ in range(LOGIN_LIMIT):
        _login(client)

    for _ in range(20):
        assert client.get("/recipes").status_code == 200
