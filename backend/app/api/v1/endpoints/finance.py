from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user, require_roles, verify_farm_access
from app.core.database import get_db
from app.models.field import CropCycle, Field
from app.models.finance import Expense, HarvestRecord
from app.models.user import User
from app.schemas.finance import (
    ExpenseCreate,
    ExpenseRead,
    HarvestCreate,
    HarvestRead,
    SyncBatchRequest,
    SyncBatchResult,
)
from app.services.analytics_service import compute_farm_performance
from app.services.sync_service import process_sync_batch

router = APIRouter(tags=["finance", "harvests", "analytics", "sync"])


@router.get("/expenses", response_model=list[ExpenseRead])
async def list_expenses(
    farm_id: int | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[Expense]:
    stmt = select(Expense).order_by(Expense.incurred_at.desc(), Expense.id.desc())
    if farm_id is not None:
        stmt = stmt.where(Expense.farm_id == farm_id)
    return list((await db.scalars(stmt)).all())


@router.post("/expenses", response_model=ExpenseRead, status_code=status.HTTP_201_CREATED)
async def create_expense(
    payload: ExpenseCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_roles("owner", "manager")),
) -> Expense:
    await verify_farm_access(db, payload.farm_id, current_user)
    expense = Expense(**payload.model_dump(), source_ref="manual")
    db.add(expense)
    await db.commit()
    await db.refresh(expense)
    return expense


@router.get("/harvests", response_model=list[HarvestRead])
async def list_harvests(
    field_id: int | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[HarvestRecord]:
    stmt = select(HarvestRecord).order_by(
        HarvestRecord.harvested_at.desc(), HarvestRecord.id.desc()
    )
    if field_id is not None:
        stmt = stmt.where(HarvestRecord.field_id == field_id)
    return list((await db.scalars(stmt)).all())


@router.post("/harvests", response_model=HarvestRead, status_code=status.HTTP_201_CREATED)
async def create_harvest(
    payload: HarvestCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles("owner", "manager", "agronomist", "worker")),
) -> HarvestRecord:
    cycle = await db.get(CropCycle, payload.crop_cycle_id)
    field = await db.get(Field, payload.field_id)
    if not cycle or not field:
        raise HTTPException(status_code=404, detail="Crop cycle or field not found")
    if cycle.field_id != field.id:
        raise HTTPException(status_code=400, detail="Crop cycle does not belong to this field")
    harvest = HarvestRecord(**payload.model_dump())
    db.add(harvest)
    cycle.stage = "harvested"
    cycle.status = "completed"
    cycle.actual_harvest_date = payload.harvested_at
    await db.commit()
    await db.refresh(harvest)
    return harvest


@router.get("/farms/{farm_id}/performance")
async def get_farm_performance(
    farm_id: int,
    refresh: bool = Query(default=False),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> dict:
    await verify_farm_access(db, farm_id, current_user)
    return await compute_farm_performance(db, farm_id, use_cache=not refresh)


@router.post("/sync/batch", response_model=SyncBatchResult)
async def sync_offline_batch(
    payload: SyncBatchRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> SyncBatchResult:
    return await process_sync_batch(db, payload, current_user)
