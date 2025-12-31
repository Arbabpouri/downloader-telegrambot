import sys
import os

sys.path.append(os.path.dirname(os.path.dirname((os.path.abspath(__file__)))))

from rq import Worker, Queue
from redis import Redis
from settings.config import REDIS_DB, REDIS_HOST, REDIS_PORT, REDIS_PASSWORD, QUEUE_NAME
from workers.task.youtube_media_info_task import youtube_get_media_info_task

redis_conn = Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, password=REDIS_PASSWORD)

if __name__ == "__main__":
    queues = [Queue(QUEUE_NAME, connection=redis_conn)]

    worker = Worker(queues)
    worker.work(with_scheduler=True)
