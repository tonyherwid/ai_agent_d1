from fastapi import FastAPI, UploadFile, File, BackgroundTasks, HTTPException, Response
import os
import uuid
from http import HTTPStatus
from pydantic import BaseModel
import tasks.celery_task as celeryTask
from celery.result import AsyncResult

class ResearchInput(BaseModel):
    topic: str
    style: str
    current_year: str | None = None
    language: str | None = None

class ResearchStatus(BaseModel):
    task_id: str
    status: str
    result: str | None = None
    error: str | None = None

app = FastAPI()
@app.post("/test")
async def test():
    # Simulate research process
    return {"message": "Research completed successfully."}

@app.post("/research")
async def research(researchInput: ResearchInput):
    task = celeryTask.research.delay(researchInput.topic, researchInput.style)
    return {"task_id": task.id}

@app.post("/market_research")
async def market_research(researchInput: ResearchInput):
    task = celeryTask.market_research.delay(researchInput.topic, researchInput.style, researchInput.current_year)
    return {"task_id": task.id}

@app.post("/system_analyst")
async def system_analyst(researchInput: ResearchInput):
    task = celeryTask.system_analyst.delay(researchInput.topic, researchInput.style)
    return {"task_id": task.id}

@app.post("/development")
async def development(researchInput: ResearchInput):
    task = celeryTask.development.delay(researchInput.topic, researchInput.language)
    return {"task_id": task.id}

@app.get("/status/{task_id}", response_model=ResearchStatus)
async def get_status(task_id: str):
    task_result = celeryTask.celery_app.AsyncResult(task_id)
    if task_result.state == "PENDING":
        return ResearchStatus(task_id=task_id, status="PENDING")
    elif task_result.state == "RUNNING":
        return ResearchStatus(task_id=task_id, status="RUNNING")
    elif task_result.state == "SUCCESS":
        return ResearchStatus(task_id=task_id, status="SUCCESS", result=task_result.result)
    elif task_result.state == "FAILURE":
        return ResearchStatus(task_id=task_id, status="FAILURE", error=str(task_result.result))
    else:
        raise HTTPException(status_code=HTTPStatus.INTERNAL_SERVER_ERROR, detail="Unknown task state")