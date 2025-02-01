from celery import Celery
from src.config.settings import get_settings

settings = get_settings()

celery_app = Celery(
    "conversation_analysis",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_track_started=True,
    task_serializer='json',
    result_serializer='json',
    accept_content=['json'],
    task_default_queue='analysis-requests-queue',
    imports=["src.services.main_services.service_conversation_flow_analysis"],
)
