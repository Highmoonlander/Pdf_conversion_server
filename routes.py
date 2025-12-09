
import os
import fastapi
from rq import Queue
from tasks import *
from redis import Redis
from dependencies.utilities import LOGGER
redis_conn = Redis(host="localhost", port=6379, db=0)
queue = Queue(connection=redis_conn)

app = fastapi.FastAPI()
    

@app.get("/")
def ping():
    return {"message": "pong"}

# @app.post("/convert")
# async def convert(file: UploadFile = File(...)):
#     file_path = os.path.join("uploads", file.filename)
#     try:
#         with open(file_path, "wb") as buffer:
#             while chunk := await file.read(1024 * 1024):  # Read file in chunks
#                 buffer.write(chunk)


#         job = queue.enqueue(convert_to_pdf)
#         return {"message": "job enqueued", "job_id": job.id}
#     except Exception as e:
#         return {"message": "error", "job_id": None}


@app.get("/convert")
def convert():
    try:
        job = queue.enqueue(convert_to_pdf2)
        LOGGER.info("Job enqueued successfully: %s", job.id)
        return {"message": "job enqueued", "job_id": job.id}
    except Exception as e:
        LOGGER.error("Failed to enqueue job: %s", str(e))
        return {"message": "error", "job_id": None, "error": str(e)}


@app.get("/job/{job_id}")
def get_job(job_id: str):
    try:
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

            LOGGER.info("Job details retrieved: %s", job_id)
            return response
        else:
            LOGGER.warning("Job not found: %s", job_id)
            return {"message": "job not found"}
    except Exception as e:
        LOGGER.error("Failed to fetch job details: %s", str(e))
        return {"message": "error", "error": str(e)}