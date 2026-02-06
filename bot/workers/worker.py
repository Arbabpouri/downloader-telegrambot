import sys
import os

sys.path.append(os.path.dirname(os.path.dirname((os.path.abspath(__file__)))))

from bot.workers.queues import download_tasks_queue
from rq import Worker

def main():
    queues = [download_tasks_queue]

    worker = Worker(queues)
    worker.work(with_scheduler=True)
    

if __name__ == "__main__":
    main()
