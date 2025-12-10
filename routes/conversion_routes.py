
import os
import fastapi
from rq import Queue
from services.pdf_conversion import convert_to_pdf
from redis import Redis
from dependencies.utilities import LOGGER
from fastapi import UploadFile, File

redis_conn = Redis(host="localhost", port=6379, db=0)
queue = Queue(connection=redis_conn)

app = fastapi.FastAPI()
    
@app.get("/")
def ping():
    return {"message": "pong"}

@app.post("/convert")
async def convert(file: UploadFile = File(...)):
    if not file.filename:
        return {"message": "no file provided", "job_id": None}
    try:
        uploads_dir = os.path.join(os.getcwd(), "uploads")
        os.makedirs(uploads_dir, exist_ok=True)

        file_path = os.path.join(uploads_dir, file.filename)
        with open(file_path, "wb") as buffer:
            while chunk := await file.read(1024 * 1024):  # Read file in chunks
                buffer.write(chunk)

        LOGGER.info(f"File saved at: {file_path}")
        job = queue.enqueue(convert_to_pdf, file_path)
        LOGGER.info("Job enqueued successfully: %s", job.id)

        return {"message": "job enqueued", "job_id": job.id}
    except Exception as e:
        LOGGER.error("Failed to enqueue job: %s", str(e))
        return {"message": "error", "job_id": None}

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