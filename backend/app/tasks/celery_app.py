from celery import Celery

from app.core.config import get_settings

settings = get_settings()

celery_app = Celery(
    "farmos",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    task_acks_late=True,
    task_default_retry_delay=30,
    task_routes={"app.tasks.farm_tasks.*": {"queue": "farmos"}},
)
