from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from .jobs import submit_task, task_status, task_result
from .config import validate_config
from .github_client import GitHubError
from .ui import HTML

app=FastAPI(title="Qwen Amplifier",version="0.1.0")
class TaskRequest(BaseModel):
    task: str=Field(min_length=1,max_length=12000)

@app.get("/health")
async def health(): return {"ok":True,"service":"qwen-amplifier","version":"0.1.0"}

@app.post("/api/tasks")
async def create_task(body: TaskRequest):
    try: validate_config(); return await submit_task(body.task)
    except (ValueError,RuntimeError,GitHubError) as e: raise HTTPException(status_code=400,detail=str(e))

@app.get("/api/tasks/{run_id}")
async def get_task(run_id:int):
    try: validate_config(); return await task_status(run_id)
    except GitHubError as e: raise HTTPException(status_code=502,detail=str(e))

@app.get("/api/tasks/{run_id}/result")
async def get_result(run_id:int):
    try: validate_config(); return await task_result(run_id)
    except GitHubError as e: raise HTTPException(status_code=502,detail=str(e))

@app.get("/",response_class=HTMLResponse)
async def home(): return HTML
