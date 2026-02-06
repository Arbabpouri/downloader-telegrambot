from redis import Redis
from rq import Queue
from bot.settings.config import REDIS_DB, REDIS_HOST, REDIS_PORT, REDIS_PASSWORD, QUEUE_NAME

redis = Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    password=REDIS_PASSWORD
)

download_tasks_queue = Queue(name=QUEUE_NAME, connection=redis)
