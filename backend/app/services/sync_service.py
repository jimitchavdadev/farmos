from datetime import UTC, date, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.field import CropCycle, Field
from app.models.finance import Expense, HarvestRecord, SyncQueueLog
from app.models.operations import WorkerTask
from app.models.user import Farm, User
from app.schemas.finance import SyncBatchRequest, SyncBatchResult


async def process_sync_batch(
    db: AsyncSession, batch: SyncBatchRequest, current_user: User
) -> SyncBatchResult:
    applied = 0
    duplicates_skipped = 0
    errors: list[str] = []

    for mutation in batch.mutations:
        existing = await db.scalar(
            select(SyncQueueLog).where(
                SyncQueueLog.client_mutation_id == mutation.client_mutation_id
            )
        )
        if existing:
            duplicates_skipped += 1
            continue

        try:
            await _apply_mutation(db, mutation.entity_type, mutation.payload, current_user)
            db.add(
                SyncQueueLog(
                    client_mutation_id=mutation.client_mutation_id,
                    entity_type=mutation.entity_type,
                    payload=mutation.payload,
                    status="applied",
                )
            )
            await db.flush()
            applied += 1
        except Exception as exc:
            errors.append(f"{mutation.client_mutation_id}: {exc}")

    await db.commit()
    return SyncBatchResult(
        applied=applied,
        duplicates_skipped=duplicates_skipped,
        errors=errors,
        synced_at=datetime.now(UTC),
    )


async def _apply_mutation(
    db: AsyncSession, entity_type: str, payload: dict, current_user: User
) -> None:
    if entity_type == "task_status":
        task = await db.get(WorkerTask, int(payload["task_id"]))
        if not task:
            raise ValueError("Task not found")
        task.status = str(payload["status"])
        if "actual_hours" in payload:
            task.actual_hours = float(payload["actual_hours"])
        if task.status == "completed" and task.actual_hours > 0:
            ref = f"task:{task.id}"
            if not await db.scalar(select(Expense).where(Expense.source_ref == ref)):
                field = await db.get(Field, task.field_id)
                if field:
                    db.add(
                        Expense(
                            farm_id=field.farm_id,
                            field_id=field.id,
                            crop_cycle_id=task.crop_cycle_id,
                            category="labour",
                            description=f"Labour: {task.title} ({task.actual_hours}h)",
                            amount=round(task.actual_hours * task.hourly_rate, 2),
                            incurred_at=datetime.now(UTC).date(),
                            source_ref=ref,
                        )
                    )
        return

    if entity_type == "expense":
        if current_user.role not in ("owner", "manager"):
            raise PermissionError("Only owner or manager can sync expenses")
        farm_id = int(payload["farm_id"])
        farm = await db.get(Farm, farm_id)
        if not farm or (
            current_user.role in ("owner", "manager") and farm.owner_id != current_user.id
        ):
            raise PermissionError("Farm not found or not owned by user")
        db.add(
            Expense(
                farm_id=farm_id,
                field_id=payload.get("field_id"),
                crop_cycle_id=payload.get("crop_cycle_id"),
                category=str(payload["category"]),
                description=str(payload["description"]),
                amount=float(payload["amount"]),
                incurred_at=date.fromisoformat(str(payload["incurred_at"])),
                source_ref="offline_sync",
            )
        )
        return

    if entity_type == "harvest":
        cycle = await db.get(CropCycle, int(payload["crop_cycle_id"]))
        field = await db.get(Field, int(payload["field_id"]))
        if not cycle or not field or cycle.field_id != field.id:
            raise ValueError("Invalid crop_cycle_id or field_id")
        harvest_dt = date.fromisoformat(str(payload["harvested_at"]))
        db.add(
            HarvestRecord(
                crop_cycle_id=cycle.id,
                field_id=field.id,
                quantity_kg=float(payload["quantity_kg"]),
                quality_grade=str(payload.get("quality_grade", "A")),
                moisture_pct=float(payload.get("moisture_pct", 13.5)),
                unit_price=float(payload.get("unit_price", 0.45)),
                storage_lot=str(payload.get("storage_lot", "SILO-01")),
                harvested_at=harvest_dt,
                notes=str(payload.get("notes", "")),
            )
        )
        cycle.stage = "harvested"
        cycle.status = "completed"
        cycle.actual_harvest_date = harvest_dt
        return

    raise ValueError(f"Unsupported entity_type: {entity_type}")
