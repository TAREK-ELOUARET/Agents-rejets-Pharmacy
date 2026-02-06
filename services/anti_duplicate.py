from __future__ import annotations
from sqlalchemy.orm import Session
from db.models import Rejection
from domain.enums import RejectStatus

TERMINAL_STATUSES = {RejectStatus.CLOSED_ACCEPTED, RejectStatus.IN_FOLLOW_UP}

def is_duplicate_block(db: Session, invoice_id: str, emitter: str, reject_code: str | None, fingerprint: str) -> tuple[bool, Rejection | None]:
    """Hard rule: do not resubmit if already accepted or already resubmitted without change."""
    q = (
        db.query(Rejection)
        .filter(Rejection.invoice_id == invoice_id)
        .filter(Rejection.emitter == emitter)
        .filter(Rejection.reject_code == reject_code)
        .order_by(Rejection.created_at.desc())
    ).all()
    for r in q:
        if r.fingerprint == fingerprint and r.status in TERMINAL_STATUSES.union({RejectStatus.RESUBMITTED}):
            return True, r
    return False, None
