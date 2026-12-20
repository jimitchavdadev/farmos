from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user, require_roles
from app.core.database import get_db
from app.models.field import Field
from app.models.operations import InputItem, WorkerTask
from app.models.user import Farm, User
from app.schemas.operations import (
    InputItemCreate,
    InputItemRead,
    InputUsageCreate,
    InputUsageRead,
    WorkerTaskCreate,
    WorkerTaskRead,
    WorkerTaskUpdate,
)
from app.services.operations_service import apply_input_usage, update_worker_task

router = APIRouter(tags=["inputs", "tasks"])


@router.get("/inputs", response_model=list[InputItemRead])
async def list_inputs(
    farm_id: int | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[InputItem]:
    stmt = select(InputItem).order_by(InputItem.id)
    if farm_id is not None:
        stmt = stmt.where(InputItem.farm_id == farm_id)
    return list((await db.scalars(stmt)).all())


@router.post("/inputs", response_model=InputItemRead, status_code=status.HTTP_201_CREATED)
async def create_input(
    payload: InputItemCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles("owner", "manager", "agronomist")),
) -> InputItem:
    if not await db.get(Farm, payload.farm_id):
        raise HTTPException(status_code=404, detail="Farm not found")
    item = InputItem(**payload.model_dump())
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


@router.post("/inputs/usage", response_model=InputUsageRead, status_code=status.HTTP_201_CREATED)
async def record_input_usage(
    payload: InputUsageCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles("owner", "manager", "agronomist", "worker")),
):
    return await apply_input_usage(db, payload)


@router.get("/tasks", response_model=list[WorkerTaskRead])
async def list_tasks(
    field_id: int | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[WorkerTask]:
    stmt = select(WorkerTask).order_by(WorkerTask.due_date, WorkerTask.id)
    if field_id is not None:
        stmt = stmt.where(WorkerTask.field_id == field_id)
    if status_filter is not None:
        stmt = stmt.where(WorkerTask.status == status_filter)
    return list((await db.scalars(stmt)).all())


@router.post("/tasks", response_model=WorkerTaskRead, status_code=status.HTTP_201_CREATED)
async def create_task(
    payload: WorkerTaskCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles("owner", "manager", "agronomist")),
) -> WorkerTask:
    if not await db.get(Field, payload.field_id):
        raise HTTPException(status_code=404, detail="Field not found")
    task = WorkerTask(**payload.model_dump())
    db.add(task)
    await db.commit()
    await db.refresh(task)
    return task


@router.patch("/tasks/{task_id}", response_model=WorkerTaskRead)
async def patch_task(
    task_id: int,
    payload: WorkerTaskUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> WorkerTask:
    return await update_worker_task(db, task_id, payload)
