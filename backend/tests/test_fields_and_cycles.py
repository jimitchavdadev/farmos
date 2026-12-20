import pytest
from httpx import AsyncClient

VALID_POLY = {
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
async def test_field_creation_and_crop_cycle_workflow(client: AsyncClient, manager_token: str):
    headers = {"Authorization": f"Bearer {manager_token}"}
    farm_resp = await client.post(
        "/api/v1/farms",
        json={"name": "Green Acre", "region": "Delta"},
        headers=headers,
    )
    assert farm_resp.status_code == 201
    farm_id = farm_resp.json()["id"]

    field_resp = await client.post(
        "/api/v1/fields",
        json={
            "farm_id": farm_id,
            "name": "Block Alpha",
            "soil_type": "Clay Loam",
            "boundary_geojson": VALID_POLY,
        },
        headers=headers,
    )
    assert field_resp.status_code == 201
    field = field_resp.json()
    assert field["area_ha"] > 10.0

    bad_poly = await client.post(
        "/api/v1/fields",
        json={
            "farm_id": farm_id,
            "name": "Bad Block",
            "soil_type": "Loam",
            "boundary_geojson": {"type": "Point", "coordinates": [0, 0]},
        },
        headers=headers,
    )
    assert bad_poly.status_code == 422

    cycle_resp = await client.post(
        "/api/v1/crop-cycles",
        json={
            "field_id": field["id"],
            "crop_name": "Wheat",
            "variety": "Patwin",
            "season": "2026-Spring",
            "planting_date": "2026-02-01",
            "expected_harvest_date": "2026-06-15",
            "target_yield_kg": 45000,
        },
        headers=headers,
    )
    assert cycle_resp.status_code == 201
    cycle_id = cycle_resp.json()["id"]

    bad_dates = await client.post(
        "/api/v1/crop-cycles",
        json={
            "field_id": field["id"],
            "crop_name": "Wheat",
            "season": "2026-Spring",
            "planting_date": "2026-06-15",
            "expected_harvest_date": "2026-02-01",
            "target_yield_kg": 1000,
        },
        headers=headers,
    )
    assert bad_dates.status_code == 422

    stage_resp = await client.patch(
        f"/api/v1/crop-cycles/{cycle_id}/stage",
        json={"stage": "flowering"},
        headers=headers,
    )
    assert stage_resp.status_code == 200
    assert stage_resp.json()["stage"] == "flowering"
