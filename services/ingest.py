from __future__ import annotations
from sqlalchemy.orm import Session
from db.models import Rejection
from services.fingerprint import compute_fingerprint
from services.anti_duplicate import is_duplicate_block
from services.audit import log_event
from domain.enums import AuditEventType, RejectStatus
from datetime import datetime


def ingest_reject(db: Session, normalized: dict, raw: dict) -> Rejection:
    invoice_id = normalized["invoice_id"]
    emitter = normalized["emitter"]
    organism = normalized.get("organism")
    reject_code = normalized.get("reject_code")
    reject_label = normalized.get("reject_label", "")
    fp = compute_fingerprint(invoice_id, emitter, organism, reject_code, reject_label, normalized)

    blocked, prev = is_duplicate_block(db, invoice_id, emitter, reject_code, fp)
    if blocked:
        # Create record but in follow-up/closed, no action
        r = Rejection(
            invoice_id=invoice_id,
            emitter=emitter,
            organism=organism,
            reject_code=reject_code,
            reject_label=reject_label,
            patient_id=normalized.get("patient_id"),
            status=RejectStatus.IN_FOLLOW_UP,
            fingerprint=fp,
            raw_payload=raw,
            normalized_payload=normalized,
            created_at=datetime.utcnow(),
        )
        db.add(r)
        db.flush()
        log_event(db, r.id, AuditEventType.DUPLICATE_BLOCKED, reason="anti_duplicate", meta={"previous_id": getattr(prev, "id", None)})
        return r

    r = Rejection(
        invoice_id=invoice_id,
        emitter=emitter,
        organism=organism,
        reject_code=reject_code,
        reject_label=reject_label,
        patient_id=normalized.get("patient_id"),
        status=RejectStatus.NEW,
        fingerprint=fp,
        raw_payload=raw,
        normalized_payload=normalized,
        created_at=datetime.utcnow(),
    )
    db.add(r)
    db.flush()
    log_event(db, r.id, AuditEventType.CREATED, reason="ingest")
    return r
