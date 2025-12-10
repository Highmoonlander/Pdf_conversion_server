import uvicorn
import redis
import multiprocessing
from rq import Queue
from rq_win.worker import WindowsWorker
from dependencies.utilities import LOGGER
from routes.conversion_routes import app

def start_worker():
    redis_conn = redis.Redis(host="localhost", port=6379, db=0)
    # listen_queues = ["default"]

    def worker_thread():
        # with Connection(redis_conn):
        queue = Queue("default", connection=redis_conn)
        worker = WindowsWorker([queue], connection=redis_conn)
        LOGGER.info("[Worker] Started worker loop")
        worker.work(with_scheduler=False)

    worker_thread()
    LOGGER.info("[System] Worker thread started")

if __name__ == "__main__":
    # Start worker in a separate process (allows signal handlers to work)
    worker_process = multiprocessing.Process(target=start_worker, daemon=True)
    worker_process.start()
    # Start FastAPI server
    uvicorn.run(app, host="127.0.0.1", port=8000, log_level="debug")