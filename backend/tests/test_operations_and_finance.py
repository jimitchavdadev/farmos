import pytest
from httpx import AsyncClient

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


@pytest.mark.asyncio
async def test_input_usage_task_labour_harvest_and_kpis(client: AsyncClient, manager_token: str):
    headers = {"Authorization": f"Bearer {manager_token}"}
    farm_id = (
        await client.post(
            "/api/v1/farms", json={"name": "Ops Farm", "region": "North"}, headers=headers
        )
    ).json()["id"]
    field_id = (
        await client.post(
            "/api/v1/fields",
            json={
                "farm_id": farm_id,
                "name": "East Plot",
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
                "crop_name": "Maize",
                "season": "2026-Summer",
                "planting_date": "2026-04-01",
                "expected_harvest_date": "2026-08-20",
                "target_yield_kg": 80000,
            },
            headers=headers,
        )
    ).json()["id"]

    input_id = (
        await client.post(
            "/api/v1/inputs",
            json={
                "farm_id": farm_id,
                "name": "NPK 20-20-20",
                "category": "fertilizer",
                "unit": "kg",
                "quantity_on_hand": 100.0,
                "reorder_threshold": 50.0,
                "unit_cost": 2.5,
            },
            headers=headers,
        )
    ).json()["id"]

    overdraw = await client.post(
        "/api/v1/inputs/usage",
        json={"input_id": input_id, "crop_cycle_id": cycle_id, "quantity_used": 150.0},
        headers=headers,
    )
    assert overdraw.status_code == 409

    usage = await client.post(
        "/api/v1/inputs/usage",
        json={"input_id": input_id, "crop_cycle_id": cycle_id, "quantity_used": 60.0},
        headers=headers,
    )
    assert usage.status_code == 201
    assert usage.json()["total_cost"] == 150.0

    task_id = (
        await client.post(
            "/api/v1/tasks",
            json={
                "field_id": field_id,
                "crop_cycle_id": cycle_id,
                "title": "Irrigate block",
                "due_date": "2026-05-01",
                "estimated_hours": 3,
                "hourly_rate": 20.0,
            },
            headers=headers,
        )
    ).json()["id"]

    done = await client.patch(
        f"/api/v1/tasks/{task_id}",
        json={"status": "completed", "actual_hours": 4.0},
        headers=headers,
    )
    assert done.status_code == 200

    harvest = await client.post(
        "/api/v1/harvests",
        json={
            "crop_cycle_id": cycle_id,
            "field_id": field_id,
            "quantity_kg": 10000.0,
            "quality_grade": "A",
            "moisture_pct": 13.0,
            "unit_price": 0.5,
            "storage_lot": "SILO-1",
            "harvested_at": "2026-08-22",
        },
        headers=headers,
    )
    assert harvest.status_code == 201

    perf = await client.get(f"/api/v1/farms/{farm_id}/performance?refresh=true", headers=headers)
    assert perf.status_code == 200
    data = perf.json()
    assert data["total_expenses"] == 230.0
    assert data["total_revenue"] == 5000.0
    assert data["gross_margin"] == 4770.0
    assert data["low_stock_count"] == 1
