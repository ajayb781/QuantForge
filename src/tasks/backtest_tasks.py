import time

from src.tasks.celery_app import celery_app


@celery_app.task
def test_task(a, b):

    time.sleep(5)

    return a + b