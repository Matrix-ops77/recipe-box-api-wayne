"""The auth routes, exercised through app.test_client()."""


def _register(client, username="newbie"):
    return client.post(
        "/register",
        json={
            "username": username,
            "email": username + "@example.com",
            "password": "pw12345",
        },
    )


def test_register_returns_the_user_without_a_hash(client):
    response = _register(client)
    assert response.status_code == 201
    body = response.get_json()
    assert body["username"] == "newbie"
    assert "password" not in body
    assert "password_hash" not in body


def test_register_without_a_field_is_400(client):
    response = client.post("/register", json={"username": "newbie"})
    assert response.status_code == 400
    assert response.get_json() == {"error": "username, email, and password are required"}


def test_register_with_a_taken_username_is_409(client):
    _register(client)
    response = _register(client)
    assert response.status_code == 409
    assert response.get_json() == {"error": "username or email already taken"}


def test_register_with_a_taken_email_is_409(client):
    _register(client, "first")
    response = client.post(
        "/register",
        json={"username": "second", "email": "first@example.com", "password": "pw12345"},
    )
    assert response.status_code == 409


def test_login_without_a_field_is_400(client):
    response = client.post("/login", json={"username": "newbie"})
    assert response.status_code == 400
    assert response.get_json() == {"error": "username and password are required"}


def test_login_returns_a_token_and_the_role(client):
    _register(client)
    response = client.post("/login", json={"username": "newbie", "password": "pw12345"})
    assert response.status_code == 200
    body = response.get_json()
    assert body["role"] == "user"
    assert body["token"]
    assert "password_hash" not in body


def test_login_with_an_unknown_username_is_401(client):
    response = client.post("/login", json={"username": "nobody", "password": "pw12345"})
    assert response.status_code == 401
    assert response.get_json() == {"error": "invalid credentials"}


def test_login_with_a_wrong_password_is_401(client):
    _register(client)
    response = client.post("/login", json={"username": "newbie", "password": "wrong"})
    assert response.status_code == 401
    assert response.get_json() == {"error": "invalid credentials"}


def test_the_token_works_on_a_protected_route(client):
    _register(client)
    token = client.post(
        "/login", json={"username": "newbie", "password": "pw12345"}
    ).get_json()["token"]
    response = client.post(
        "/recipes",
        json={"title": "Tacos", "ingredients": "shell, beef"},
        headers={"Authorization": "Bearer " + token},
    )
    assert response.status_code == 201
