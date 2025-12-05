import fastapi
from rq import Queue
from tasks import convert_to_pdf
from redis import Redis

redis_conn = Redis(host="localhost", port=6379, db=0)
queue = Queue(connection=redis_conn)

app = fastapi.FastAPI()


@app.get("/")
def ping():
    return {"message": "pong"}

@app.get("/convert")
def convert():
    job = queue.enqueue(convert_to_pdf)
    return {"message": "job enqueued", "job_id": job.id}

@app.get("/job/{job_id}")
def get_job(job_id: str):
    job = queue.fetch_job(job_id)
    if job:
        response = {
            "message": "job found",
            "job_id": job.id,
            "status": job.get_status(),
            "result": job.result,
        }
        
        # Add error information if job failed
        if job.is_failed:
            response["error"] = str(job.exc_info) if job.exc_info else "Unknown error"
        
        # Add timing information if available
        if job.started_at:
            response["started_at"] = job.started_at.isoformat()
        if job.ended_at:
            response["ended_at"] = job.ended_at.isoformat()
        if job.created_at:
            response["created_at"] = job.created_at.isoformat()
            
        return response
    else:
        return {"message": "job not found"}