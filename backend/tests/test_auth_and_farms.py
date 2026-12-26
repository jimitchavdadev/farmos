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


@pytest.mark.asyncio
async def test_farm_ownership_isolation_and_sync_rbac(client: AsyncClient, manager_token: str):
    farm = await client.post(
        "/api/v1/farms",
        json={"name": "Manager A Farm", "region": "North"},
        headers={"Authorization": f"Bearer {manager_token}"},
    )
    farm_id = farm.json()["id"]

    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "m2@example.com",
            "full_name": "Manager Two",
            "password": "StrongPassword123",
            "role": "manager",
        },
    )
    m2_tok = (
        await client.post(
            "/api/v1/auth/login",
            data={"username": "m2@example.com", "password": "StrongPassword123"},
        )
    ).json()["access_token"]

    assert (
        await client.get(
            f"/api/v1/farms/{farm_id}/performance", headers={"Authorization": f"Bearer {m2_tok}"}
        )
    ).status_code == 403
    assert (
        await client.get("/api/v1/farms", headers={"Authorization": f"Bearer {m2_tok}"})
    ).json() == []

    await client.post(
        "/api/v1/auth/register",
        json={
            "email": "w2@example.com",
            "full_name": "Worker Two",
            "password": "StrongPassword123",
            "role": "worker",
        },
    )
    w2_tok = (
        await client.post(
            "/api/v1/auth/login",
            data={"username": "w2@example.com", "password": "StrongPassword123"},
        )
    ).json()["access_token"]

    sync_res = await client.post(
        "/api/v1/sync/batch",
        json={
            "mutations": [
                {
                    "client_mutation_id": "w-exp-1",
                    "entity_type": "expense",
                    "payload": {
                        "farm_id": farm_id,
                        "category": "other",
                        "description": "Hack",
                        "amount": 999,
                        "incurred_at": "2026-05-01",
                    },
                }
            ]
        },
        headers={"Authorization": f"Bearer {w2_tok}"},
    )
    assert sync_res.status_code == 200
    assert sync_res.json()["applied"] == 0
    assert len(sync_res.json()["errors"]) == 1
