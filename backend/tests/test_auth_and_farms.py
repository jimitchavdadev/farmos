import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_endpoint(client: AsyncClient):
    resp = await client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_register_login_and_rbac(client: AsyncClient):
    reg = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "worker1@example.com",
            "full_name": "Field Worker",
            "password": "WorkerPassword123",
            "role": "worker",
        },
    )
    assert reg.status_code == 201

    dup = await client.post(
        "/api/v1/auth/register",
        json={
            "email": "worker1@example.com",
            "full_name": "Field Worker",
            "password": "WorkerPassword123",
            "role": "worker",
        },
    )
    assert dup.status_code == 409

    bad_login = await client.post(
        "/api/v1/auth/login",
        data={"username": "worker1@example.com", "password": "wrong"},
    )
    assert bad_login.status_code == 401

    login = await client.post(
        "/api/v1/auth/login",
        data={"username": "worker1@example.com", "password": "WorkerPassword123"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]

    me = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["role"] == "worker"

    forbidden = await client.post(
        "/api/v1/farms",
        json={"name": "Unauthorized Farm", "region": "West"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert forbidden.status_code == 403


@pytest.mark.asyncio
async def test_unauthenticated_access_rejected(client: AsyncClient):
    resp = await client.get("/api/v1/farms")
    assert resp.status_code == 401
