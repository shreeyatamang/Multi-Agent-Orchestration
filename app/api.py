import uuid
from fastapi import FastAPI
from pydantic import BaseModel
from celery.result import AsyncResult

from app.celery_app import celery, start_task, resume_task

api = FastAPI()


class NewTask(BaseModel):
    task: str


class Answer(BaseModel):
    answer: str


@api.post("/tasks")
def create_task(body: NewTask):
    thread_id = str(uuid.uuid4())[:8]
    job = start_task.delay(thread_id, body.task)
    return {"thread_id": thread_id, "job_id": job.id}


@api.post("/tasks/{thread_id}/answer")
def answer_task(thread_id: str, body: Answer):
    job = resume_task.delay(thread_id, body.answer)
    return {"job_id": job.id}


@api.get("/jobs/{job_id}")
def job_status(job_id: str):
    job = AsyncResult(job_id, app=celery)
    if not job.ready():
        return {"status": "running"}
    if job.failed():
        return {"status": "error", "report": f"The job failed: {job.result}"}
    return job.result