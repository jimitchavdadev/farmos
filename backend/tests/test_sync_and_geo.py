import pytest
from httpx import AsyncClient

from app.services.geo_service import compute_polygon_metrics

POLY = {
    "type": "Polygon",
    "coordinates": [
        [
            [-121.745, 38.545],
            [-121.740, 38.545],
            [-121.740, 38.549],
            [-121.745, 38.549],
            [-121.745, 38.545],
        ]
    ],
}


def test_compute_polygon_metrics_rejects_invalid_geometry():
    with pytest.raises(ValueError):
        compute_polygon_metrics({"type": "Polygon", "coordinates": []})


@pytest.mark.asyncio
async def test_offline_sync_idempotency_and_list_endpoints(client: AsyncClient, manager_token: str):
    headers = {"Authorization": f"Bearer {manager_token}"}
    farm_id = (
        await client.post(
            "/api/v1/farms",
            json={"name": "Sync Farm", "region": "South"},
            headers=headers,
        )
    ).json()["id"]
    field_id = (
        await client.post(
            "/api/v1/fields",
            json={
                "farm_id": farm_id,
                "name": "Sync Field",
                "soil_type": "Loam",
                "boundary_geojson": POLY,
            },
            headers=headers,
        )
    ).json()["id"]
    cycle_id = (
        await client.post(
            "/api/v1/crop-cycles",
            json={
                "field_id": field_id,
                "crop_name": "Barley",
                "season": "2026-Spring",
                "planting_date": "2026-02-01",
                "expected_harvest_date": "2026-06-01",
                "target_yield_kg": 15000,
            },
            headers=headers,
        )
    ).json()["id"]
    task_id = (
        await client.post(
            "/api/v1/tasks",
            json={"field_id": field_id, "title": "Scout weeds", "due_date": "2026-03-10"},
            headers=headers,
        )
    ).json()["id"]

    batch = {
        "mutations": [
            {
                "client_mutation_id": "mut-001",
                "entity_type": "expense",
                "payload": {
                    "farm_id": farm_id,
                    "category": "machinery",
                    "description": "Fuel pump repair",
                    "amount": 120.0,
                    "incurred_at": "2026-05-10",
                },
            },
            {
                "client_mutation_id": "mut-002",
                "entity_type": "task_status",
                "payload": {"task_id": task_id, "status": "completed", "actual_hours": 2.5},
            },
            {
                "client_mutation_id": "mut-003",
                "entity_type": "harvest",
                "payload": {
                    "crop_cycle_id": cycle_id,
                    "field_id": field_id,
                    "quantity_kg": 14000,
                    "harvested_at": "2026-06-02",
                },
            },
        ]
    }
    first = await client.post("/api/v1/sync/batch", json=batch, headers=headers)
    assert first.status_code == 200
    assert first.json()["applied"] == 3
    assert first.json()["duplicates_skipped"] == 0

    second = await client.post("/api/v1/sync/batch", json=batch, headers=headers)
    assert second.status_code == 200
    assert second.json()["applied"] == 0
    assert second.json()["duplicates_skipped"] == 3

    for ep in [
        "/api/v1/farms",
        "/api/v1/fields",
        "/api/v1/crop-cycles",
        "/api/v1/inputs",
        "/api/v1/tasks",
        "/api/v1/expenses",
        "/api/v1/harvests",
    ]:
        r = await client.get(ep, headers=headers)
        assert r.status_code == 200
