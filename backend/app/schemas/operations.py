from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class InputItemCreate(BaseModel):
    farm_id: int
    name: str = Field(min_length=2, max_length=120)
    category: str = Field(pattern="^(seed|fertilizer|pesticide|fuel|water)$")
    unit: str = Field(min_length=1, max_length=24)
    quantity_on_hand: float = Field(ge=0)
    reorder_threshold: float = Field(ge=0, default=10.0)
    unit_cost: float = Field(ge=0)


class InputItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    farm_id: int
    name: str
    category: str
    unit: str
    quantity_on_hand: float
    reorder_threshold: float
    unit_cost: float
    updated_at: datetime


class InputUsageCreate(BaseModel):
    input_id: int
    crop_cycle_id: int
    quantity_used: float = Field(gt=0)
    notes: str = ""


class InputUsageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    input_id: int
    crop_cycle_id: int
    quantity_used: float
    total_cost: float
    applied_at: datetime
    notes: str


class WorkerTaskCreate(BaseModel):
    field_id: int
    crop_cycle_id: int | None = None
    assignee_id: int | None = None
    title: str = Field(min_length=2, max_length=160)
    task_type: str = Field(default="field_work", max_length=40)
    due_date: date
    estimated_hours: float = Field(gt=0, default=2.0)
    hourly_rate: float = Field(ge=0, default=15.0)
    notes: str = ""


class WorkerTaskUpdate(BaseModel):
    status: str = Field(pattern="^(pending|in_progress|completed|cancelled)$")
    actual_hours: float | None = Field(default=None, ge=0)
    notes: str | None = None


class WorkerTaskRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    field_id: int
    crop_cycle_id: int | None
    assignee_id: int | None
    title: str
    task_type: str
    status: str
    due_date: date
    estimated_hours: float
    actual_hours: float
    hourly_rate: float
    notes: str
    created_at: datetime
