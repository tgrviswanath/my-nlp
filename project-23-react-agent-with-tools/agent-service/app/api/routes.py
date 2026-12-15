from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.agent import run
from app.core.knowledge import add_document, get_stats
from app.core.tools import TOOLS, get_tool_schemas

router = APIRouter(prefix="/api/v1", tags=["agent"])


class AgentInput(BaseModel):
    message: str
    session_id: str = "default"


class DocInput(BaseModel):
    text: str
    source: str = "user"


@router.post("/agent/chat")
def agent_chat(body: AgentInput):
    """Run the ReAct agent. Returns answer + full reasoning trace."""
    try:
        result = run(body.message)
        return {
            "session_id": body.session_id,
            "answer": result["answer"],
            "steps": result["steps"],
            "iterations": result["iterations"],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/agent/docs")
def add_doc(body: DocInput):
    """Add a document to the agent's knowledge base."""
    try:
        return add_document(body.text, body.source)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/agent/tools")
def list_tools():
    """List all available tools with descriptions + JSON schemas."""
    return {
        "tools": [
            {
                "name": name,
                "description": desc,
                "parameters": params,
            }
            for name, (_, desc, params) in TOOLS.items()
        ],
        "function_calling_schemas": get_tool_schemas(),
        "protocol": "json_tool_call",
    }


@router.get("/agent/stats")
def kb_stats():
    """Knowledge base statistics."""
    return get_stats()
