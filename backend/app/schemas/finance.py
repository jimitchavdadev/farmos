from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ExpenseCreate(BaseModel):
    farm_id: int
    field_id: int | None = None
    crop_cycle_id: int | None = None
    category: str = Field(pattern="^(input|labour|machinery|irrigation|other)$")
    description: str = Field(min_length=2, max_length=240)
    amount: float = Field(gt=0)
    incurred_at: date


class ExpenseRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    farm_id: int
    field_id: int | None
    crop_cycle_id: int | None
    category: str
    description: str
    amount: float
    incurred_at: date
    source_ref: str


class HarvestCreate(BaseModel):
    crop_cycle_id: int
    field_id: int
    quantity_kg: float = Field(gt=0)
    quality_grade: str = Field(default="A", pattern="^(A|B|C)$")
    moisture_pct: float = Field(ge=0, le=100, default=13.5)
    unit_price: float = Field(ge=0, default=0.45)
    storage_lot: str = Field(default="SILO-01", max_length=64)
    harvested_at: date
    notes: str = ""


class HarvestRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    crop_cycle_id: int
    field_id: int
    quantity_kg: float
    quality_grade: str
    moisture_pct: float
    unit_price: float
    storage_lot: str
    harvested_at: date
    notes: str


class SyncMutation(BaseModel):
    client_mutation_id: str = Field(min_length=4, max_length=80)
    entity_type: str = Field(pattern="^(task_status|expense|harvest)$")
    payload: dict[str, Any]


class SyncBatchRequest(BaseModel):
    mutations: list[SyncMutation] = Field(max_length=100)


class SyncBatchResult(BaseModel):
    applied: int
    duplicates_skipped: int
    errors: list[str]
    synced_at: datetime
