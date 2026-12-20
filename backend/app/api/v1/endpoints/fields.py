from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_user, require_roles
from app.core.database import get_db
from app.models.field import CropCycle, Field
from app.models.user import Farm, User
from app.schemas.field import (
    CropCycleCreate,
    CropCycleRead,
    CropCycleStageUpdate,
    FieldCreate,
    FieldRead,
)
from app.services.geo_service import compute_polygon_metrics

router = APIRouter(tags=["fields", "crop-cycles"])


@router.get("/fields", response_model=list[FieldRead])
async def list_fields(
    farm_id: int | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[Field]:
    stmt = select(Field).order_by(Field.id)
    if farm_id is not None:
        stmt = stmt.where(Field.farm_id == farm_id)
    return list((await db.scalars(stmt)).all())


@router.post("/fields", response_model=FieldRead, status_code=status.HTTP_201_CREATED)
async def create_field(
    payload: FieldCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles("owner", "manager", "agronomist")),
) -> Field:
    farm = await db.get(Farm, payload.farm_id)
    if not farm:
        raise HTTPException(status_code=404, detail="Farm not found")

    try:
        area_ha, lat, lng = compute_polygon_metrics(payload.boundary_geojson)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    field = Field(
        farm_id=payload.farm_id,
        name=payload.name,
        soil_type=payload.soil_type,
        area_ha=area_ha,
        centroid_lat=lat,
        centroid_lng=lng,
        boundary_geojson=payload.boundary_geojson,
    )
    db.add(field)
    farm.total_area_ha = round(farm.total_area_ha + area_ha, 2)
    await db.commit()
    await db.refresh(field)
    return field


@router.get("/crop-cycles", response_model=list[CropCycleRead])
async def list_crop_cycles(
    field_id: int | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
) -> list[CropCycle]:
    stmt = select(CropCycle).order_by(CropCycle.planting_date)
    if field_id is not None:
        stmt = stmt.where(CropCycle.field_id == field_id)
    return list((await db.scalars(stmt)).all())


@router.post("/crop-cycles", response_model=CropCycleRead, status_code=status.HTTP_201_CREATED)
async def create_crop_cycle(
    payload: CropCycleCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles("owner", "manager", "agronomist")),
) -> CropCycle:
    if payload.expected_harvest_date <= payload.planting_date:
        raise HTTPException(
            status_code=422, detail="expected_harvest_date must be after planting_date"
        )
    field = await db.get(Field, payload.field_id)
    if not field:
        raise HTTPException(status_code=404, detail="Field not found")

    cycle = CropCycle(**payload.model_dump())
    db.add(cycle)
    await db.commit()
    await db.refresh(cycle)
    return cycle


@router.patch("/crop-cycles/{cycle_id}/stage", response_model=CropCycleRead)
async def update_crop_stage(
    cycle_id: int,
    payload: CropCycleStageUpdate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_roles("owner", "manager", "agronomist")),
) -> CropCycle:
    cycle = await db.get(CropCycle, cycle_id)
    if not cycle:
        raise HTTPException(status_code=404, detail="Crop cycle not found")
    cycle.stage = payload.stage
    if payload.status is not None:
        cycle.status = payload.status
    if payload.stage == "harvested" and not cycle.actual_harvest_date:
        cycle.actual_harvest_date = datetime.now(UTC).date()
        cycle.status = "completed"
    await db.commit()
    await db.refresh(cycle)
    return cycle
