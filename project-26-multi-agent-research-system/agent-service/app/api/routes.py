import asyncio
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from app.core.supervisor import run_research, get_task
import json

router = APIRouter(prefix="/api/v1", tags=["research"])


class ResearchInput(BaseModel):
    topic: str


@router.post("/research/run")
def research_run(body: ResearchInput):
    """Run the full multi-agent research pipeline (synchronous)."""
    if not body.topic.strip():
        raise HTTPException(400, "Topic cannot be empty")
    try:
        return run_research(body.topic.strip())
    except Exception as e:
        raise HTTPException(500, str(e))


@router.get("/research/{task_id}")
def get_research(task_id: str):
    """Get research task result and event log."""
    task = get_task(task_id)
    if not task:
        raise HTTPException(404, f"Task '{task_id}' not found")
    return task


@router.get("/research/{task_id}/stream")
async def stream_events(task_id: str):
    """SSE stream of agent events for a running task."""
    async def event_generator():
        sent = 0
        for _ in range(120):  # max 2 minutes
            task = get_task(task_id)
            if not task:
                yield f"data: {json.dumps({'error': 'Task not found'})}\n\n"
                break
            events = task.get("events", [])
            while sent < len(events):
                yield f"data: {json.dumps(events[sent])}\n\n"
                sent += 1
            if task.get("status") in ("complete", "error"):
                yield f"data: {json.dumps({'status': task['status']})}\n\n"
                break
            await asyncio.sleep(1)

    return StreamingResponse(event_generator(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache",
                                      "X-Accel-Buffering": "no"})
