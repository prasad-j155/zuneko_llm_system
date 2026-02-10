from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import uvicorn

# Imports for Sync (Instant)
from src.router.intelligent_router import IntelligentRouter

# Imports for Async (Queued)
from src.queue.worker import process_llm_request, celery_app
from celery.result import AsyncResult

app = FastAPI(title="Zuneko AI Gateway", version="2.0.0")

# Initialize Router for Sync requests
router_system = IntelligentRouter()

class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]
    model: Optional[str] = "auto"

# --- HEALTH CHECK ---
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# --- ENDPOINT 1: SYNC (Instant Response) ---
# Use this for testing basic routing
@app.post("/v1/chat/completions")
async def chat_completions(request: ChatRequest):
    try:
        user_prompt = request.messages[-1].content
        # Direct call to router (waits for response)
        response = await router_system.route_request(user_prompt)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- ENDPOINT 2: ASYNC (Scalable Queue) ---
# Use this for high traffic (Assignment Part 3)
@app.post("/v1/chat/async")
async def submit_job(request: ChatRequest):
    try:
        user_prompt = request.messages[-1].content
        # Send to Redis Queue (returns immediately)
        task = process_llm_request.delay(user_prompt)
        return {
            "status": "queued",
            "task_id": task.id,
            "message": "Request queued. Check status at /v1/task/{task_id}"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# --- ENDPOINT 3: CHECK STATUS ---
@app.get("/v1/task/{task_id}")
async def get_task_status(task_id: str):
    task_result = AsyncResult(task_id, app=celery_app)
    if task_result.ready():
        if task_result.successful():
            return {"status": "completed", "result": task_result.result}
        else:
            return {"status": "failed", "error": str(task_result.result)}
    return {"status": "processing"}

if __name__ == "__main__":
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)