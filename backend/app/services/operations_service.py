from datetime import UTC, datetime

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.field import CropCycle, Field
from app.models.finance import Expense
from app.models.operations import InputItem, InputUsage, WorkerTask
from app.schemas.operations import InputUsageCreate, WorkerTaskUpdate


async def apply_input_usage(db: AsyncSession, payload: InputUsageCreate) -> InputUsage:
    input_item = await db.get(InputItem, payload.input_id)
    if not input_item:
        raise HTTPException(status_code=404, detail="Input item not found")

    cycle = await db.get(CropCycle, payload.crop_cycle_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Crop cycle not found")

    field = await db.get(Field, cycle.field_id)
    if not field or field.farm_id != input_item.farm_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Input item and crop cycle must belong to the same farm",
        )

    if input_item.quantity_on_hand < payload.quantity_used:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Insufficient stock: {input_item.quantity_on_hand} {input_item.unit} available",
        )

    total_cost = round(payload.quantity_used * input_item.unit_cost, 2)
    input_item.quantity_on_hand = round(input_item.quantity_on_hand - payload.quantity_used, 3)
    input_item.updated_at = datetime.now(UTC)

    usage = InputUsage(
        input_id=input_item.id,
        crop_cycle_id=cycle.id,
        quantity_used=payload.quantity_used,
        total_cost=total_cost,
        notes=payload.notes,
    )
    db.add(usage)
    await db.flush()

    expense = Expense(
        farm_id=input_item.farm_id,
        field_id=field.id,
        crop_cycle_id=cycle.id,
        category="input",
        description=f"Applied {payload.quantity_used} {input_item.unit} of {input_item.name}",
        amount=total_cost,
        incurred_at=datetime.now(UTC).date(),
        source_ref=f"input_usage:{usage.id}",
    )
    db.add(expense)
    await db.commit()
    await db.refresh(usage)
    return usage


async def update_worker_task(
    db: AsyncSession, task_id: int, payload: WorkerTaskUpdate
) -> WorkerTask:
    task = await db.get(WorkerTask, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Worker task not found")

    task.status = payload.status
    if payload.actual_hours is not None:
        task.actual_hours = payload.actual_hours
    if payload.notes is not None:
        task.notes = payload.notes

    if task.status == "completed" and task.actual_hours > 0:
        ref = f"task:{task.id}"
        existing = await db.scalar(select(Expense).where(Expense.source_ref == ref))
        if not existing:
            field = await db.get(Field, task.field_id)
            if field:
                labour_cost = round(task.actual_hours * task.hourly_rate, 2)
                db.add(
                    Expense(
                        farm_id=field.farm_id,
                        field_id=field.id,
                        crop_cycle_id=task.crop_cycle_id,
                        category="labour",
                        description=f"Labour: {task.title} ({task.actual_hours}h)",
                        amount=labour_cost,
                        incurred_at=datetime.now(UTC).date(),
                        source_ref=ref,
                    )
                )

    await db.commit()
    await db.refresh(task)
    return task
