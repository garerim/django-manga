from celery import shared_task
import time

@shared_task
def long_task(manga_id):
    time.sleep(1) 
    return f"Tâche terminée pour le manga {manga_id}"
