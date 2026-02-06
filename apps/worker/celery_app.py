from __future__ import annotations
from celery import Celery
from core.config import settings

celery_app = Celery(
    "agent_rejets",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["apps.worker.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)
