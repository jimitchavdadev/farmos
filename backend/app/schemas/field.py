from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class FieldCreate(BaseModel):
    farm_id: int
    name: str = Field(min_length=2, max_length=120)
    soil_type: str = Field(default="Loam", max_length=64)
    boundary_geojson: dict[str, Any]

    @field_validator("boundary_geojson")
    @classmethod
    def validate_geojson_polygon(cls, value: dict[str, Any]) -> dict[str, Any]:
        gtype = value.get("type")
        coords = value.get("coordinates")
        if gtype != "Polygon" or not isinstance(coords, list) or len(coords) == 0:
            raise ValueError("boundary_geojson must be a GeoJSON Polygon with coordinates")
        ring = coords[0]
        if not isinstance(ring, list) or len(ring) < 4:
            raise ValueError("Polygon outer ring must have at least 4 coordinate pairs")
        return value


class FieldRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    farm_id: int
    name: str
    soil_type: str
    area_ha: float
    centroid_lat: float
    centroid_lng: float
    boundary_geojson: dict[str, Any]
    created_at: datetime


class CropCycleCreate(BaseModel):
    field_id: int
    crop_name: str = Field(min_length=2, max_length=100)
    variety: str = Field(default="Standard", max_length=100)
    season: str = Field(min_length=2, max_length=40)
    planting_date: date
    expected_harvest_date: date
    target_yield_kg: float = Field(ge=0)


class CropCycleStageUpdate(BaseModel):
    stage: str = Field(pattern="^(planned|planted|vegetative|flowering|ripening|harvested)$")
    status: str | None = Field(default=None, pattern="^(active|completed|cancelled)$")


class CropCycleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    field_id: int
    crop_name: str
    variety: str
    season: str
    planting_date: date
    expected_harvest_date: date
    actual_harvest_date: date | None
    stage: str
    target_yield_kg: float
    status: str
