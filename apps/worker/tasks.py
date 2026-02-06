from __future__ import annotations
from apps.worker.celery_app import celery_app
from db.session import SessionLocal
from services.process import process_rejection
from db.models import Rejection
from datetime import datetime, timedelta

@celery_app.task(name="process_rejection_task")
def process_rejection_task(rejection_id: int) -> dict:
    db = SessionLocal()
    try:
        r = process_rejection(db, rejection_id)
        db.commit()
        return {"id": r.id, "status": r.status, "family": r.family, "priority": r.priority}
    finally:
        db.close()

@celery_app.task(name="process_pending_rejections")
def process_pending_rejections(limit: int = 50) -> dict:
    db = SessionLocal()
    try:
        rows = (
            db.query(Rejection)
            .filter(Rejection.status == "nouveau_rejet")
            .order_by(Rejection.created_at.asc())
            .limit(limit)
            .all()
        )
        out = []
        for r in rows:
            rr = process_rejection(db, r.id)
            out.append({"id": rr.id, "status": rr.status})
        db.commit()
        return {"processed": len(out), "items": out}
    finally:
        db.close()
