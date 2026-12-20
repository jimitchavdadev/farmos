from datetime import UTC, date, datetime
from typing import Any

from sqlalchemy import JSON, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Expense(Base):
    __tablename__ = "expenses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    farm_id: Mapped[int] = mapped_column(ForeignKey("farms.id"), nullable=False, index=True)
    field_id: Mapped[int | None] = mapped_column(ForeignKey("fields.id"), nullable=True, index=True)
    crop_cycle_id: Mapped[int | None] = mapped_column(
        ForeignKey("crop_cycles.id"), nullable=True, index=True
    )
    category: Mapped[str] = mapped_column(String(40), nullable=False)
    description: Mapped[str] = mapped_column(String(240), nullable=False)
    amount: Mapped[float] = mapped_column(Float, nullable=False)
    incurred_at: Mapped[date] = mapped_column(Date, nullable=False)
    source_ref: Mapped[str] = mapped_column(String(80), default="manual", nullable=False)

    farm: Mapped["Farm"] = relationship("Farm", back_populates="expenses")


class HarvestRecord(Base):
    __tablename__ = "harvest_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    crop_cycle_id: Mapped[int] = mapped_column(
        ForeignKey("crop_cycles.id"), nullable=False, index=True
    )
    field_id: Mapped[int] = mapped_column(ForeignKey("fields.id"), nullable=False, index=True)
    quantity_kg: Mapped[float] = mapped_column(Float, nullable=False)
    quality_grade: Mapped[str] = mapped_column(String(8), default="A", nullable=False)
    moisture_pct: Mapped[float] = mapped_column(Float, default=13.5, nullable=False)
    unit_price: Mapped[float] = mapped_column(Float, default=0.45, nullable=False)
    storage_lot: Mapped[str] = mapped_column(String(64), default="SILO-01", nullable=False)
    harvested_at: Mapped[date] = mapped_column(Date, nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)

    crop_cycle: Mapped["CropCycle"] = relationship("CropCycle", back_populates="harvests")
    field: Mapped["Field"] = relationship("Field", back_populates="harvests")


class SyncQueueLog(Base):
    __tablename__ = "sync_queue_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    client_mutation_id: Mapped[str] = mapped_column(
        String(80), unique=True, index=True, nullable=False
    )
    entity_type: Mapped[str] = mapped_column(String(40), nullable=False)
    payload: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="applied", nullable=False)
    synced_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )
