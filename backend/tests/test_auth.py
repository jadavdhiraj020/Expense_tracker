from httpx import AsyncClient


async def test_register(client: AsyncClient):
    response = await client.post(
        "/auth/register",
        json={"email": "new@example.com", "password": "password123"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "new@example.com"
    assert "id" in data


async def test_register_duplicate_email(client: AsyncClient):
    await client.post(
        "/auth/register",
        json={"email": "dup@example.com", "password": "password123"},
    )
    response = await client.post(
        "/auth/register",
        json={"email": "dup@example.com", "password": "password123"},
    )
    assert response.status_code == 400


async def test_register_short_password(client: AsyncClient):
    response = await client.post(
        "/auth/register",
        json={"email": "short@example.com", "password": "123"},
    )
    assert response.status_code == 422


async def test_login(client: AsyncClient):
    await client.post(
        "/auth/register",
        json={"email": "login@example.com", "password": "password123"},
    )
    response = await client.post(
        "/auth/login",
        data={"username": "login@example.com", "password": "password123"},
    )
    assert response.status_code == 200
    assert "access_token" in response.json()


async def test_login_invalid_credentials(client: AsyncClient):
    response = await client.post(
        "/auth/login",
        data={"username": "no@example.com", "password": "wrong"},
    )
    assert response.status_code == 401


async def test_get_profile(auth_client: AsyncClient):
    response = await auth_client.get("/auth/me")
    assert response.status_code == 200
    assert response.json()["email"] == "test@example.com"


async def test_get_profile_unauthorized(client: AsyncClient):
    response = await client.get("/auth/me")
    assert response.status_code == 401
