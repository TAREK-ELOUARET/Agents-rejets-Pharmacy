from __future__ import annotations
from fastapi import FastAPI, Depends, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from core.logging import setup_logging
from db.session import get_db
from db.models import Rejection, PlannedAction, AuditEvent
from services.ingest import ingest_reject
from services.process import process_rejection
from services.rollback import rollback_last
from domain.models import RejectPayload
from datetime import datetime, date
from sqlalchemy import func

setup_logging()

app = FastAPI(title="Agent Rejets RO/AMC", version="0.1.0")
templates = Jinja2Templates(directory="apps/api/templates")


@app.get("/health")
def health():
    return {"status": "ok", "ts": datetime.utcnow().isoformat()}


@app.get("/", include_in_schema=False)
def root():
    return RedirectResponse(url="/ui", status_code=302)


@app.get("/ui", response_class=HTMLResponse, include_in_schema=False)
def ui(request: Request, status: str | None = None, db: Session = Depends(get_db)):
    q = db.query(Rejection).order_by(Rejection.created_at.desc())
    if status:
        q = q.filter(Rejection.status == status)
    rows = q.limit(200).all()
    statuses = [s[0] for s in db.query(Rejection.status).distinct().all()]
    return templates.TemplateResponse("index.html", {"request": request, "rows": rows, "statuses": sorted(statuses), "selected_status": status})


@app.get("/ui/rejections/{rid}", response_class=HTMLResponse, include_in_schema=False)
def ui_detail(request: Request, rid: int, db: Session = Depends(get_db)):
    r = db.query(Rejection).get(rid)
    if not r:
        return HTMLResponse("Not found", status_code=404)
    actions = db.query(PlannedAction).filter(PlannedAction.rejection_id == rid).order_by(PlannedAction.due_at.asc().nulls_last()).all()
    audits = db.query(AuditEvent).filter(AuditEvent.rejection_id == rid).order_by(AuditEvent.created_at.desc()).limit(200).all()
    return templates.TemplateResponse("detail.html", {"request": request, "r": r, "actions": actions, "audits": audits})


@app.post("/ui/rejections/{rid}/process", include_in_schema=False)
def ui_process(rid: int, db: Session = Depends(get_db)):
    process_rejection(db, rid)
    db.commit()
    return RedirectResponse(url=f"/ui/rejections/{rid}", status_code=303)


@app.post("/ui/rejections/{rid}/rollback", include_in_schema=False)
def ui_rollback(rid: int, db: Session = Depends(get_db)):
    ok = rollback_last(db, rid)
    if ok:
        db.commit()
    return RedirectResponse(url=f"/ui/rejections/{rid}", status_code=303)


# --- API endpoints ---
@app.get("/rejections")
def list_rejections(limit: int = 100, db: Session = Depends(get_db)):
    rows = db.query(Rejection).order_by(Rejection.created_at.desc()).limit(min(limit, 500)).all()
    return [{"id": r.id, "invoice_id": r.invoice_id, "emitter": r.emitter, "organism": r.organism,
             "reject_code": r.reject_code, "status": r.status, "family": r.family, "priority": r.priority,
             "created_at": r.created_at} for r in rows]


@app.get("/rejections/{rid}")
def get_rejection(rid: int, db: Session = Depends(get_db)):
    r = db.query(Rejection).get(rid)
    if not r:
        return {"error": "not_found"}
    return {
        "id": r.id,
        "invoice_id": r.invoice_id,
        "emitter": r.emitter,
        "organism": r.organism,
        "reject_code": r.reject_code,
        "reject_label": r.reject_label,
        "patient_id": r.patient_id,
        "family": r.family,
        "priority": r.priority,
        "status": r.status,
        "attempt_count": r.attempt_count,
        "next_action_at": r.next_action_at,
        "normalized_payload": r.normalized_payload,
        "raw_payload": r.raw_payload,
        "created_at": r.created_at,
        "updated_at": r.updated_at,
    }


@app.post("/rejections/ingest")
def ingest(payload: RejectPayload, db: Session = Depends(get_db)):
    r = ingest_reject(db, normalized=payload.model_dump(), raw=payload.raw or payload.model_dump())
    db.commit()
    return {"id": r.id, "status": r.status}


@app.post("/rejections/{rid}/process")
def process(rid: int, db: Session = Depends(get_db)):
    r = process_rejection(db, rid)
    db.commit()
    return {"id": r.id, "status": r.status, "family": r.family, "priority": r.priority}


@app.post("/rejections/{rid}/rollback")
def rollback(rid: int, db: Session = Depends(get_db)):
    ok = rollback_last(db, rid)
    if ok:
        db.commit()
    return {"ok": ok}


@app.get("/reports/daily")
def report_daily(day: str | None = None, db: Session = Depends(get_db)):
    if day:
        d = date.fromisoformat(day)
    else:
        d = date.today()
    start = datetime(d.year, d.month, d.day)
    end = start.replace(hour=23, minute=59, second=59)

    rows = (
        db.query(Rejection.status, func.count(Rejection.id))
        .filter(Rejection.created_at >= start)
        .filter(Rejection.created_at <= end)
        .group_by(Rejection.status)
        .all()
    )
    return {"date": d.isoformat(), "counts": {status: cnt for status, cnt in rows}}
