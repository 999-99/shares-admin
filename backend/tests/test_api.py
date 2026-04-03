"""Integration tests for API endpoints.

These tests run against a live server (default http://localhost:8000).
Start the backend with `uvicorn app.main:app` before running.
Set TEST_API_URL env var to override the URL.
"""
import os
import pytest
from httpx import AsyncClient

BASE_URL = os.environ.get("TEST_API_URL", "http://localhost:8000")


@pytest.fixture
async def client():
    async with AsyncClient(base_url=BASE_URL, timeout=10) as c:
        yield c


async def login(client: AsyncClient, username="admin", password="admin123") -> str:
    resp = await client.post("/api/auth/login", json={"username": username, "password": password})
    assert resp.status_code == 200
    return resp.json()["access_token"]


# --- Health ---

@pytest.mark.asyncio
async def test_health(client: AsyncClient):
    resp = await client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


# --- Auth ---

@pytest.mark.asyncio
async def test_login_success(client: AsyncClient):
    resp = await client.post("/api/auth/login", json={"username": "admin", "password": "admin123"})
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient):
    resp = await client.post("/api/auth/login", json={"username": "admin", "password": "wrong"})
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_login_nonexistent_user(client: AsyncClient):
    resp = await client.post("/api/auth/login", json={"username": "nobody", "password": "x"})
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me(client: AsyncClient):
    token = await login(client)
    resp = await client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["username"] == "admin"
    assert data["role"]["name"] == "admin"


@pytest.mark.asyncio
async def test_me_no_token(client: AsyncClient):
    resp = await client.get("/api/auth/me")
    assert resp.status_code in (401, 403)


# --- Products ---

@pytest.mark.asyncio
async def test_list_products(client: AsyncClient):
    token = await login(client)
    resp = await client.get("/api/products", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert "total" in data
    assert data["total"] >= 8


@pytest.mark.asyncio
async def test_filter_products_by_type(client: AsyncClient):
    token = await login(client)
    resp = await client.get("/api/products", params={"type": "bond"}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert all(p["type"] == "bond" for p in items)


@pytest.mark.asyncio
async def test_filter_products_by_status(client: AsyncClient):
    token = await login(client)
    resp = await client.get("/api/products", params={"status": "open"}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert all(p["status"] == "open" for p in items)


@pytest.mark.asyncio
async def test_search_products_by_keyword(client: AsyncClient):
    token = await login(client)
    resp = await client.get("/api/products", params={"keyword": "稳健"}, headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    items = resp.json()["items"]
    assert len(items) >= 1
    assert any("稳健" in p["name"] for p in items)


# --- Customers ---

@pytest.mark.asyncio
async def test_list_customers(client: AsyncClient):
    token = await login(client)
    resp = await client.get("/api/customers", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] >= 8


@pytest.mark.asyncio
async def test_customer_detail(client: AsyncClient):
    token = await login(client)
    headers = {"Authorization": f"Bearer {token}"}
    list_resp = await client.get("/api/customers", headers=headers)
    first_id = list_resp.json()["items"][0]["id"]
    resp = await client.get(f"/api/customers/{first_id}", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["id"] == first_id


@pytest.mark.asyncio
async def test_customer_holdings(client: AsyncClient):
    token = await login(client)
    headers = {"Authorization": f"Bearer {token}"}
    list_resp = await client.get("/api/customers", headers=headers)
    first_id = list_resp.json()["items"][0]["id"]
    resp = await client.get(f"/api/customers/{first_id}/holdings", headers=headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


@pytest.mark.asyncio
async def test_customer_follow_ups(client: AsyncClient):
    token = await login(client)
    headers = {"Authorization": f"Bearer {token}"}
    list_resp = await client.get("/api/customers", headers=headers)
    first_id = list_resp.json()["items"][0]["id"]
    resp = await client.get(f"/api/customers/{first_id}/follow-ups", headers=headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


# --- Dashboard ---

@pytest.mark.asyncio
async def test_dashboard_stats(client: AsyncClient):
    token = await login(client)
    resp = await client.get("/api/dashboard/stats", headers={"Authorization": f"Bearer {token}"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_products"] >= 8
    assert data["total_customers"] >= 8
    assert "aum_by_type" in data
    assert "products_by_status" in data
    assert "top_customers" in data
    assert "monthly_customers" in data
    assert "nav_trends" in data
