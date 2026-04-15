from httpx import AsyncClient


async def create_category(client: AsyncClient) -> int:
    response = await client.post("/categories/", json={"name": "Food"})
    return response.json()["id"]


async def test_create_expense(auth_client: AsyncClient):
    cat_id = await create_category(auth_client)
    response = await auth_client.post(
        "/expenses/",
        json={
            "amount": 25.50,
            "date": "2024-01-15",
            "description": "Lunch",
            "category_id": cat_id,
        },
    )
    assert response.status_code == 201
    assert response.json()["amount"] == 25.50


async def test_negative_amount_rejected(auth_client: AsyncClient):
    cat_id = await create_category(auth_client)
    response = await auth_client.post(
        "/expenses/",
        json={"amount": -10, "date": "2024-01-15", "category_id": cat_id},
    )
    assert response.status_code == 422


async def test_zero_amount_rejected(auth_client: AsyncClient):
    cat_id = await create_category(auth_client)
    response = await auth_client.post(
        "/expenses/",
        json={"amount": 0, "date": "2024-01-15", "category_id": cat_id},
    )
    assert response.status_code == 422


async def test_list_expenses(auth_client: AsyncClient):
    cat_id = await create_category(auth_client)
    await auth_client.post(
        "/expenses/",
        json={"amount": 10, "date": "2024-01-15", "category_id": cat_id},
    )
    await auth_client.post(
        "/expenses/",
        json={"amount": 20, "date": "2024-01-16", "category_id": cat_id},
    )
    response = await auth_client.get("/expenses/")
    assert response.status_code == 200
    assert len(response.json()) == 2


async def test_get_expense(auth_client: AsyncClient):
    cat_id = await create_category(auth_client)
    create_resp = await auth_client.post(
        "/expenses/",
        json={"amount": 10, "date": "2024-01-15", "category_id": cat_id},
    )
    expense_id = create_resp.json()["id"]
    response = await auth_client.get(f"/expenses/{expense_id}")
    assert response.status_code == 200
    assert response.json()["amount"] == 10


async def test_update_expense(auth_client: AsyncClient):
    cat_id = await create_category(auth_client)
    create_resp = await auth_client.post(
        "/expenses/",
        json={"amount": 10, "date": "2024-01-15", "category_id": cat_id},
    )
    expense_id = create_resp.json()["id"]
    response = await auth_client.put(
        f"/expenses/{expense_id}", json={"amount": 30}
    )
    assert response.status_code == 200
    assert response.json()["amount"] == 30


async def test_delete_expense(auth_client: AsyncClient):
    cat_id = await create_category(auth_client)
    create_resp = await auth_client.post(
        "/expenses/",
        json={"amount": 10, "date": "2024-01-15", "category_id": cat_id},
    )
    expense_id = create_resp.json()["id"]
    response = await auth_client.delete(f"/expenses/{expense_id}")
    assert response.status_code == 204


async def test_expense_report_date_range(auth_client: AsyncClient):
    cat_id = await create_category(auth_client)
    await auth_client.post(
        "/expenses/",
        json={"amount": 10, "date": "2024-01-10", "category_id": cat_id},
    )
    await auth_client.post(
        "/expenses/",
        json={"amount": 20, "date": "2024-01-20", "category_id": cat_id},
    )
    await auth_client.post(
        "/expenses/",
        json={"amount": 30, "date": "2024-02-10", "category_id": cat_id},
    )
    response = await auth_client.get(
        "/expenses/report",
        params={"start_date": "2024-01-01", "end_date": "2024-01-31"},
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["expenses"]) == 2
    assert data["total"] == 30


async def test_expense_report_by_category(auth_client: AsyncClient):
    cat1 = await create_category(auth_client)
    resp = await auth_client.post(
        "/categories/", json={"name": "Transport"}
    )
    cat2 = resp.json()["id"]
    await auth_client.post(
        "/expenses/",
        json={"amount": 10, "date": "2024-01-10", "category_id": cat1},
    )
    await auth_client.post(
        "/expenses/",
        json={"amount": 20, "date": "2024-01-10", "category_id": cat2},
    )
    response = await auth_client.get(
        "/expenses/report", params={"category_id": cat1}
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data["expenses"]) == 1
    assert data["total"] == 10


async def test_expense_isolation(client: AsyncClient):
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
    cat_resp = await client.post("/categories/", json={"name": "Food"})
    cat_id = cat_resp.json()["id"]
    expense_resp = await client.post(
        "/expenses/",
        json={"amount": 50, "date": "2024-01-15", "category_id": cat_id},
    )
    expense_id = expense_resp.json()["id"]

    client.headers["Authorization"] = f"Bearer {token2}"
    response = await client.get(f"/expenses/{expense_id}")
    assert response.status_code == 404


async def test_expense_invalid_category(auth_client: AsyncClient):
    response = await auth_client.post(
        "/expenses/",
        json={"amount": 10, "date": "2024-01-15", "category_id": 9999},
    )
    assert response.status_code == 400
