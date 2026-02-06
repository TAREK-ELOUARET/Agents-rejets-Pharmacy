from __future__ import annotations
from sqlalchemy.orm import Session
from db.models import AuditEvent
from domain.enums import AuditEventType
from datetime import datetime


def log_event(
    db: Session,
    rejection_id: int,
    event_type: str,
    reason: str | None = None,
    before: dict | None = None,
    after: dict | None = None,
    meta: dict | None = None,
):
    ev = AuditEvent(
        rejection_id=rejection_id,
        event_type=event_type,
        reason=reason,
        before=before,
        after=after,
        meta=meta or {},
        created_at=datetime.utcnow(),
    )
    db.add(ev)
