from datetime import UTC, date, datetime
from typing import Any

from sqlalchemy import JSON, Date, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Field(Base):
    __tablename__ = "fields"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    farm_id: Mapped[int] = mapped_column(ForeignKey("farms.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    soil_type: Mapped[str] = mapped_column(String(64), default="Loam", nullable=False)
    area_ha: Mapped[float] = mapped_column(Float, nullable=False)
    centroid_lat: Mapped[float] = mapped_column(Float, nullable=False)
    centroid_lng: Mapped[float] = mapped_column(Float, nullable=False)
    boundary_geojson: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )

    farm: Mapped["Farm"] = relationship("Farm", back_populates="fields")
    crop_cycles: Mapped[list["CropCycle"]] = relationship(
        "CropCycle", back_populates="field", cascade="all, delete-orphan"
    )
    tasks: Mapped[list["WorkerTask"]] = relationship(
        "WorkerTask", back_populates="field", cascade="all, delete-orphan"
    )
    harvests: Mapped[list["HarvestRecord"]] = relationship(
        "HarvestRecord", back_populates="field", cascade="all, delete-orphan"
    )


class CropCycle(Base):
    __tablename__ = "crop_cycles"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    field_id: Mapped[int] = mapped_column(ForeignKey("fields.id"), nullable=False, index=True)
    crop_name: Mapped[str] = mapped_column(String(100), nullable=False)
    variety: Mapped[str] = mapped_column(String(100), default="Standard", nullable=False)
    season: Mapped[str] = mapped_column(String(40), nullable=False)
    planting_date: Mapped[date] = mapped_column(Date, nullable=False)
    expected_harvest_date: Mapped[date] = mapped_column(Date, nullable=False)
    actual_harvest_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    stage: Mapped[str] = mapped_column(String(32), default="planted", nullable=False)
    target_yield_kg: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="active", nullable=False)

    field: Mapped["Field"] = relationship("Field", back_populates="crop_cycles")
    usages: Mapped[list["InputUsage"]] = relationship(
        "InputUsage", back_populates="crop_cycle", cascade="all, delete-orphan"
    )
    harvests: Mapped[list["HarvestRecord"]] = relationship(
        "HarvestRecord", back_populates="crop_cycle", cascade="all, delete-orphan"
    )
