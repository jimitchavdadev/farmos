import asyncio
from datetime import date

from sqlalchemy import select

from app.core.database import AsyncSessionLocal, Base, engine
from app.core.security import hash_password
from app.db.seed_data import SEED_CYCLES, SEED_INPUTS, SEED_POLYGONS
from app.models import (
    CropCycle,
    Expense,
    Farm,
    Field,
    HarvestRecord,
    InputItem,
    User,
    WorkerTask,
)
from app.services.geo_service import compute_polygon_metrics


async def seed_database() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        if await db.scalar(select(User).where(User.email == "manager@farmos.org")):
            return

        manager = User(
            email="manager@farmos.org",
            full_name="Elena Rostova",
            password_hash=hash_password("FarmOSDemo2026!"),
            role="manager",
        )
        worker = User(
            email="worker@farmos.org",
            full_name="Mateo Silva",
            password_hash=hash_password("WorkerDemo2026!"),
            role="worker",
        )
        db.add_all([manager, worker])
        await db.flush()

        farm = Farm(
            name="North Valley Cooperative", region="Sacramento Valley", owner_id=manager.id
        )
        db.add(farm)
        await db.flush()

        fields: list[Field] = []
        total_ha = 0.0
        for name, soil, geo in SEED_POLYGONS:
            area_ha, lat, lng = compute_polygon_metrics(geo)
            total_ha += area_ha
            fields.append(
                Field(
                    farm_id=farm.id,
                    name=name,
                    soil_type=soil,
                    area_ha=area_ha,
                    centroid_lat=lat,
                    centroid_lng=lng,
                    boundary_geojson=geo,
                )
            )
        farm.total_area_ha = round(total_ha, 2)
        db.add_all(fields)
        await db.flush()

        cycles = [
            CropCycle(
                field_id=fields[c["field_idx"]].id,
                **{k: v for k, v in c.items() if k != "field_idx"},
            )
            for c in SEED_CYCLES
        ]
        db.add_all(cycles)
        await db.flush()

        for name, cat, unit, qty, thresh, cost in SEED_INPUTS:
            db.add(
                InputItem(
                    farm_id=farm.id,
                    name=name,
                    category=cat,
                    unit=unit,
                    quantity_on_hand=qty,
                    reorder_threshold=thresh,
                    unit_cost=cost,
                )
            )

        db.add_all(
            [
                WorkerTask(
                    field_id=fields[0].id,
                    crop_cycle_id=cycles[0].id,
                    assignee_id=worker.id,
                    title="Foliar nitrogen top-dress",
                    task_type="fertilizing",
                    status="in_progress",
                    due_date=date(2026, 5, 18),
                    estimated_hours=6.0,
                    hourly_rate=22.0,
                    notes="Check nozzle pressure 3 bar",
                ),
                WorkerTask(
                    field_id=fields[1].id,
                    crop_cycle_id=cycles[1].id,
                    assignee_id=worker.id,
                    title="Drip lateral flush & valve audit",
                    task_type="irrigation",
                    status="pending",
                    due_date=date(2026, 5, 20),
                    estimated_hours=4.0,
                    hourly_rate=22.0,
                    notes="Inspect pressure regulator",
                ),
                WorkerTask(
                    field_id=fields[2].id,
                    crop_cycle_id=cycles[2].id,
                    assignee_id=worker.id,
                    title="Post-harvest stubble mulching",
                    task_type="tillage",
                    status="completed",
                    due_date=date(2026, 5, 29),
                    estimated_hours=5.0,
                    actual_hours=5.5,
                    hourly_rate=22.0,
                    notes="Completed before rain",
                ),
            ]
        )

        db.add_all(
            [
                Expense(
                    farm_id=farm.id,
                    field_id=fields[0].id,
                    crop_cycle_id=cycles[0].id,
                    category="input",
                    description="Pre-plant Urea application",
                    amount=1420.0,
                    incurred_at=date(2026, 2, 12),
                    source_ref="seed",
                ),
                Expense(
                    farm_id=farm.id,
                    field_id=fields[1].id,
                    crop_cycle_id=cycles[1].id,
                    category="machinery",
                    description="Precision planter rental",
                    amount=980.0,
                    incurred_at=date(2026, 4, 2),
                    source_ref="seed",
                ),
                Expense(
                    farm_id=farm.id,
                    field_id=fields[2].id,
                    crop_cycle_id=cycles[2].id,
                    category="labour",
                    description="Soybean harvest crew",
                    amount=1650.0,
                    incurred_at=date(2026, 5, 27),
                    source_ref="seed",
                ),
            ]
        )

        db.add(
            HarvestRecord(
                crop_cycle_id=cycles[2].id,
                field_id=fields[2].id,
                quantity_kg=64800.0,
                quality_grade="A",
                moisture_pct=12.4,
                unit_price=0.52,
                storage_lot="SILO-SOY-01",
                harvested_at=date(2026, 5, 27),
                notes="Exceeded target yield by 4.5%",
            )
        )
        await db.commit()


if __name__ == "__main__":
    asyncio.run(seed_database())
