import uvicorn
import redis
import multiprocessing
from rq import Queue, Worker
from routes import app
import threading

def start_worker():
    redis_conn = redis.Redis(host="localhost", port=6379, db=0)
    # listen_queues = ["default"]

    def worker_thread():
        # with Connection(redis_conn):\
        queue = Queue("default", connection=redis_conn)
        worker = Worker([queue], connection=redis_conn)
        print("[Worker] Started worker loop")
        worker.work(with_scheduler=False)

    t = threading.Thread(target=worker_thread, daemon=True)
    t.start()
    print("[System] Worker thread started")

if __name__ == "__main__":
    # Start worker in a separate process (allows signal handlers to work)
    worker_process = multiprocessing.Process(target=start_worker, daemon=True)
    worker_process.start()
    
    # Start FastAPI server
    uvicorn.run(app, host="127.0.0.1", port=8000)