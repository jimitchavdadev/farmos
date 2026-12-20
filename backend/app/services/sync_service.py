from datetime import UTC, date, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.finance import Expense, HarvestRecord, SyncQueueLog
from app.models.operations import WorkerTask
from app.schemas.finance import SyncBatchRequest, SyncBatchResult


async def process_sync_batch(db: AsyncSession, batch: SyncBatchRequest) -> SyncBatchResult:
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
            await _apply_mutation(db, mutation.entity_type, mutation.payload)
            db.add(
                SyncQueueLog(
                    client_mutation_id=mutation.client_mutation_id,
                    entity_type=mutation.entity_type,
                    payload=mutation.payload,
                    status="applied",
                )
            )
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


async def _apply_mutation(db: AsyncSession, entity_type: str, payload: dict) -> None:
    if entity_type == "task_status":
        task = await db.get(WorkerTask, int(payload["task_id"]))
        if not task:
            raise ValueError("Task not found")
        task.status = str(payload["status"])
        if "actual_hours" in payload:
            task.actual_hours = float(payload["actual_hours"])
        return

    if entity_type == "expense":
        db.add(
            Expense(
                farm_id=int(payload["farm_id"]),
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
        db.add(
            HarvestRecord(
                crop_cycle_id=int(payload["crop_cycle_id"]),
                field_id=int(payload["field_id"]),
                quantity_kg=float(payload["quantity_kg"]),
                quality_grade=str(payload.get("quality_grade", "A")),
                moisture_pct=float(payload.get("moisture_pct", 13.5)),
                unit_price=float(payload.get("unit_price", 0.45)),
                storage_lot=str(payload.get("storage_lot", "SILO-01")),
                harvested_at=date.fromisoformat(str(payload["harvested_at"])),
                notes=str(payload.get("notes", "")),
            )
        )
        return

    raise ValueError(f"Unsupported entity_type: {entity_type}")
