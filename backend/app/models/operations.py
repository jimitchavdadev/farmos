from datetime import UTC, date, datetime

from sqlalchemy import Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class InputItem(Base):
    __tablename__ = "inputs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    farm_id: Mapped[int] = mapped_column(ForeignKey("farms.id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    category: Mapped[str] = mapped_column(String(40), nullable=False)
    unit: Mapped[str] = mapped_column(String(24), nullable=False)
    quantity_on_hand: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    reorder_threshold: Mapped[float] = mapped_column(Float, default=10.0, nullable=False)
    unit_cost: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )

    farm: Mapped["Farm"] = relationship("Farm", back_populates="inputs")
    usages: Mapped[list["InputUsage"]] = relationship(
        "InputUsage", back_populates="input_item", cascade="all, delete-orphan"
    )


class InputUsage(Base):
    __tablename__ = "input_usages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    input_id: Mapped[int] = mapped_column(ForeignKey("inputs.id"), nullable=False, index=True)
    crop_cycle_id: Mapped[int] = mapped_column(
        ForeignKey("crop_cycles.id"), nullable=False, index=True
    )
    quantity_used: Mapped[float] = mapped_column(Float, nullable=False)
    total_cost: Mapped[float] = mapped_column(Float, nullable=False)
    applied_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)

    input_item: Mapped["InputItem"] = relationship("InputItem", back_populates="usages")
    crop_cycle: Mapped["CropCycle"] = relationship("CropCycle", back_populates="usages")


class WorkerTask(Base):
    __tablename__ = "worker_tasks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    field_id: Mapped[int] = mapped_column(ForeignKey("fields.id"), nullable=False, index=True)
    crop_cycle_id: Mapped[int | None] = mapped_column(
        ForeignKey("crop_cycles.id"), nullable=True, index=True
    )
    assignee_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True, index=True
    )
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    task_type: Mapped[str] = mapped_column(String(40), default="field_work", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="pending", nullable=False)
    due_date: Mapped[date] = mapped_column(Date, nullable=False)
    estimated_hours: Mapped[float] = mapped_column(Float, default=2.0, nullable=False)
    actual_hours: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    hourly_rate: Mapped[float] = mapped_column(Float, default=15.0, nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )

    field: Mapped["Field"] = relationship("Field", back_populates="tasks")
    assignee: Mapped["User | None"] = relationship("User", back_populates="assigned_tasks")
