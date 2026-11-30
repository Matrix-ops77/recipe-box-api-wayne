"""The real routes, exercised through app.test_client()."""


def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.get_json()["message"] == "Recipe Box API"


def test_list_recipes(client):
    response = client.get("/recipes")
    assert response.status_code == 200
    assert len(response.get_json()) == 3


def test_get_recipe(client):
    response = client.get("/recipes/2")
    assert response.status_code == 200
    assert response.get_json()["title"] == "Overnight oats"


def test_get_missing_recipe_is_404(client):
    response = client.get("/recipes/999")
    assert response.status_code == 404
    assert response.get_json() == {"error": "recipe not found"}


def test_create_requires_a_token(client):
    response = client.post("/recipes", json={"title": "x", "ingredients": "y"})
    assert response.status_code == 401


def test_register_and_login(client):
    registered = client.post(
        "/register",
        json={"username": "newbie", "email": "newbie@example.com", "password": "pw12345"},
    )
    assert registered.status_code == 201
    login = client.post("/login", json={"username": "newbie", "password": "pw12345"})
    assert login.status_code == 200
    assert login.get_json()["token"]


def test_login_with_bad_password_is_401(client):
    client.post(
        "/register",
        json={"username": "newbie", "email": "newbie@example.com", "password": "pw12345"},
    )
    response = client.post("/login", json={"username": "newbie", "password": "wrong"})
    assert response.status_code == 401


def test_create_recipe(client, registered):
    _, _, headers = registered
    response = client.post(
        "/recipes", json={"title": "Tacos", "ingredients": "shell, beef"}, headers=headers
    )
    assert response.status_code == 201
    assert response.get_json()["title"] == "Tacos"


def test_create_recipe_without_title_is_400(client, registered):
    _, _, headers = registered
    response = client.post("/recipes", json={"ingredients": "shell, beef"}, headers=headers)
    assert response.status_code == 400
    assert response.get_json() == {"error": "title and ingredients are required"}


def test_owner_can_update_their_recipe(client, registered):
    _, _, headers = registered
    created = client.post(
        "/recipes", json={"title": "Tacos", "ingredients": "shell, beef"}, headers=headers
    ).get_json()
    response = client.patch(
        "/recipes/%d" % created["id"], json={"title": "Tacos v2"}, headers=headers
    )
    assert response.status_code == 200
    assert response.get_json()["title"] == "Tacos v2"


def _login_as(client, username):
    client.post(
        "/register",
        json={"username": username, "email": username + "@example.com", "password": "pw12345"},
    )
    login = client.post("/login", json={"username": username, "password": "pw12345"}).get_json()
    return {"Authorization": "Bearer " + login["token"]}


def test_other_user_cannot_update_someone_elses_recipe(client, registered):
    _, _, headers = registered
    created = client.post(
        "/recipes", json={"title": "Tacos", "ingredients": "shell, beef"}, headers=headers
    ).get_json()

    other = _login_as(client, "intruder")
    response = client.patch("/recipes/%d" % created["id"], json={"title": "stolen"}, headers=other)
    assert response.status_code == 403


def test_other_user_cannot_delete_someone_elses_recipe(client, registered):
    _, _, headers = registered
    created = client.post(
        "/recipes", json={"title": "Tacos", "ingredients": "shell, beef"}, headers=headers
    ).get_json()

    other = _login_as(client, "intruder")
    response = client.delete("/recipes/%d" % created["id"], headers=other)
    assert response.status_code == 403


def test_update_without_a_body_is_400(client, registered):
    _, _, headers = registered
    created = client.post(
        "/recipes", json={"title": "Tacos", "ingredients": "shell, beef"}, headers=headers
    ).get_json()
    response = client.patch("/recipes/%d" % created["id"], json={}, headers=headers)
    assert response.status_code == 400
    assert response.get_json() == {"error": "a JSON body is required"}


def test_update_with_nothing_updatable_is_400(client, registered):
    _, _, headers = registered
    created = client.post(
        "/recipes", json={"title": "Tacos", "ingredients": "shell, beef"}, headers=headers
    ).get_json()
    response = client.patch("/recipes/%d" % created["id"], json={"owner_id": 99}, headers=headers)
    assert response.status_code == 400
    assert response.get_json() == {"error": "nothing to update"}


def test_update_missing_recipe_is_404(client, registered):
    _, _, headers = registered
    response = client.patch("/recipes/999", json={"title": "x"}, headers=headers)
    assert response.status_code == 404


def test_delete_missing_recipe_is_404(client, registered):
    _, _, headers = registered
    response = client.delete("/recipes/999", headers=headers)
    assert response.status_code == 404


def test_owner_can_delete_their_recipe(client, registered):
    _, _, headers = registered
    created = client.post(
        "/recipes", json={"title": "Tacos", "ingredients": "shell, beef"}, headers=headers
    ).get_json()
    response = client.delete("/recipes/%d" % created["id"], headers=headers)
    assert response.status_code == 204


def test_seeded_recipes_survive_the_whole_run(client):
    response = client.get("/recipes")
    assert response.status_code == 200
    titles = [recipe["title"] for recipe in response.get_json()]
    assert "Shakshuka" in titles
    assert "Overnight oats" in titles
    assert "Secret family hot sauce" in titles
