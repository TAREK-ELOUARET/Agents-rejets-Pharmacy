from __future__ import annotations
from sqlalchemy.orm import Session
from db.models import Rejection, RollbackSnapshot
from services.audit import log_event
from domain.enums import AuditEventType
from datetime import datetime


def create_snapshot(db: Session, r: Rejection) -> None:
    snap = RollbackSnapshot(rejection_id=r.id, snapshot={
        "status": r.status,
        "family": r.family,
        "priority": r.priority,
        "attempt_count": r.attempt_count,
        "normalized_payload": r.normalized_payload,
    })
    db.add(snap)


def rollback_last(db: Session, rejection_id: int) -> bool:
    r = db.query(Rejection).get(rejection_id)
    if not r:
        return False
    snap = (
        db.query(RollbackSnapshot)
        .filter(RollbackSnapshot.rejection_id == rejection_id)
        .order_by(RollbackSnapshot.created_at.desc())
        .first()
    )
    if not snap:
        return False

    before = {
        "status": r.status,
        "family": r.family,
        "priority": r.priority,
        "attempt_count": r.attempt_count,
        "normalized_payload": r.normalized_payload,
    }

    data = snap.snapshot or {}
    r.status = data.get("status", r.status)
    r.family = data.get("family", r.family)
    r.priority = data.get("priority", r.priority)
    r.attempt_count = data.get("attempt_count", r.attempt_count)
    r.normalized_payload = data.get("normalized_payload", r.normalized_payload)

    log_event(db, r.id, AuditEventType.ROLLBACK, reason="manual_rollback", before=before, after=data, meta={"snapshot_id": snap.id})
    return True
