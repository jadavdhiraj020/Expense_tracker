from httpx import AsyncClient


async def test_create_category(auth_client: AsyncClient):
    response = await auth_client.post("/categories/", json={"name": "Food"})
    assert response.status_code == 201
    assert response.json()["name"] == "Food"


async def test_list_categories(auth_client: AsyncClient):
    await auth_client.post("/categories/", json={"name": "Food"})
    await auth_client.post("/categories/", json={"name": "Transport"})
    response = await auth_client.get("/categories/")
    assert response.status_code == 200
    assert len(response.json()) == 2


async def test_get_category(auth_client: AsyncClient):
    create_resp = await auth_client.post(
        "/categories/", json={"name": "Food"}
    )
    cat_id = create_resp.json()["id"]
    response = await auth_client.get(f"/categories/{cat_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Food"


async def test_update_category(auth_client: AsyncClient):
    create_resp = await auth_client.post(
        "/categories/", json={"name": "Food"}
    )
    cat_id = create_resp.json()["id"]
    response = await auth_client.put(
        f"/categories/{cat_id}", json={"name": "Groceries"}
    )
    assert response.status_code == 200
    assert response.json()["name"] == "Groceries"


async def test_delete_category(auth_client: AsyncClient):
    create_resp = await auth_client.post(
        "/categories/", json={"name": "Food"}
    )
    cat_id = create_resp.json()["id"]
    response = await auth_client.delete(f"/categories/{cat_id}")
    assert response.status_code == 204


async def test_category_not_found(auth_client: AsyncClient):
    response = await auth_client.get("/categories/9999")
    assert response.status_code == 404


async def test_delete_category_cascades_expenses(auth_client: AsyncClient):
    create_resp = await auth_client.post(
        "/categories/", json={"name": "Food"}
    )
    cat_id = create_resp.json()["id"]
    expense_resp = await auth_client.post(
        "/expenses/",
        json={"amount": 25, "date": "2024-01-15", "category_id": cat_id},
    )
    expense_id = expense_resp.json()["id"]
    response = await auth_client.delete(f"/categories/{cat_id}")
    assert response.status_code == 204
    response = await auth_client.get(f"/expenses/{expense_id}")
    assert response.status_code == 404


async def test_category_isolation(client: AsyncClient):
    await client.post(
        "/auth/register",
        json={"email": "user1@example.com", "password": "password123"},
    )
    resp1 = await client.post(
        "/auth/login",
        data={"username": "user1@example.com", "password": "password123"},
    )
    token1 = resp1.json()["access_token"]

    await client.post(
        "/auth/register",
        json={"email": "user2@example.com", "password": "password123"},
    )
    resp2 = await client.post(
        "/auth/login",
        data={"username": "user2@example.com", "password": "password123"},
    )
    token2 = resp2.json()["access_token"]

    client.headers["Authorization"] = f"Bearer {token1}"
    create_resp = await client.post(
        "/categories/", json={"name": "Private"}
    )
    cat_id = create_resp.json()["id"]

    client.headers["Authorization"] = f"Bearer {token2}"
    response = await client.get(f"/categories/{cat_id}")
    assert response.status_code == 404
