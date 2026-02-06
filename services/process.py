from __future__ import annotations
from sqlalchemy.orm import Session
from db.models import Rejection, PlannedAction
from services.audit import log_event
from services.rollback import create_snapshot
from domain.enums import AuditEventType, RejectStatus, ActionType
from domain.models import RejectPayload
from domain.decision_engine import decide
from datetime import datetime


def process_rejection(db: Session, rejection_id: int) -> Rejection:
    r = db.query(Rejection).get(rejection_id)
    if not r:
        raise ValueError("Rejection not found")

    # Snapshot for rollback
    create_snapshot(db, r)

    payload = RejectPayload(**r.normalized_payload)
    decision = decide(payload)

    before = {"family": r.family, "priority": r.priority, "status": r.status}

    r.family = str(decision.family)
    r.priority = str(decision.priority)
    r.status = str(decision.status)
    r.updated_at = datetime.utcnow()

    # reset planned actions
    for a in list(r.actions):
        db.delete(a)
    db.flush()

    next_action_at = None
    for ai in decision.actions:
        pa = PlannedAction(
            rejection_id=r.id,
            type=str(ai.type),
            title=ai.title,
            payload=ai.payload,
            due_at=ai.due_at,
            blocking=ai.blocking,
            executed=False,
        )
        db.add(pa)
        if ai.due_at and (next_action_at is None or ai.due_at < next_action_at):
            next_action_at = ai.due_at

    r.next_action_at = next_action_at

    after = {"family": r.family, "priority": r.priority, "status": r.status}
    log_event(db, r.id, AuditEventType.UPDATED, reason="decision_engine", before=before, after=after, meta={"rationale": decision.rationale, "checklist": decision.checklist})
    return r


def can_resubmit(r: Rejection) -> bool:
    # No resubmit if waiting patient/organism
    return r.status in {RejectStatus.FIXED_READY, RejectStatus.QUALIFIED_TECH}
