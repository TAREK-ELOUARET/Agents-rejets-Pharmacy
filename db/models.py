from __future__ import annotations
from sqlalchemy import String, Integer, DateTime, JSON, Text, Boolean, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from db.session import Base


class Rejection(Base):
    __tablename__ = "rejections"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    invoice_id: Mapped[str] = mapped_column(String(128), index=True)
    emitter: Mapped[str] = mapped_column(String(16), index=True)
    organism: Mapped[str | None] = mapped_column(String(256), nullable=True)

    reject_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    reject_label: Mapped[str] = mapped_column(Text)

    patient_id: Mapped[str | None] = mapped_column(String(128), nullable=True)

    family: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    priority: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    status: Mapped[str] = mapped_column(String(64), default="nouveau_rejet", index=True)

    fingerprint: Mapped[str] = mapped_column(String(64), index=True)
    attempt_count: Mapped[int] = mapped_column(Integer, default=0)

    next_action_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)

    raw_payload: Mapped[dict] = mapped_column(JSON, default=dict)
    normalized_payload: Mapped[dict] = mapped_column(JSON, default=dict)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), default=datetime.utcnow, index=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), default=datetime.utcnow, onupdate=datetime.utcnow)

    actions: Mapped[list["PlannedAction"]] = relationship(back_populates="rejection", cascade="all, delete-orphan")
    audits: Mapped[list["AuditEvent"]] = relationship(back_populates="rejection", cascade="all, delete-orphan")
    snapshots: Mapped[list["RollbackSnapshot"]] = relationship(back_populates="rejection", cascade="all, delete-orphan")


class PlannedAction(Base):
    __tablename__ = "planned_actions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rejection_id: Mapped[int] = mapped_column(ForeignKey("rejections.id", ondelete="CASCADE"), index=True)
    type: Mapped[str] = mapped_column(String(64), index=True)
    title: Mapped[str] = mapped_column(String(256))
    payload: Mapped[dict] = mapped_column(JSON, default=dict)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)
    blocking: Mapped[bool] = mapped_column(Boolean, default=False)
    executed: Mapped[bool] = mapped_column(Boolean, default=False)
    executed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=False), nullable=True)

    rejection: Mapped["Rejection"] = relationship(back_populates="actions")


class AuditEvent(Base):
    __tablename__ = "audit_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rejection_id: Mapped[int] = mapped_column(ForeignKey("rejections.id", ondelete="CASCADE"), index=True)
    event_type: Mapped[str] = mapped_column(String(64), index=True)
    reason: Mapped[str | None] = mapped_column(String(256), nullable=True)
    before: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    after: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    meta: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), default=datetime.utcnow, index=True)

    rejection: Mapped["Rejection"] = relationship(back_populates="audits")


class RollbackSnapshot(Base):
    __tablename__ = "rollback_snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rejection_id: Mapped[int] = mapped_column(ForeignKey("rejections.id", ondelete="CASCADE"), index=True)
    snapshot: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=False), default=datetime.utcnow, index=True)

    rejection: Mapped["Rejection"] = relationship(back_populates="snapshots")


Index("ix_rejections_invoice_emitter_code", Rejection.invoice_id, Rejection.emitter, Rejection.reject_code)
