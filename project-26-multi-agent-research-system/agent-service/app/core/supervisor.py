"""
Supervisor Agent - orchestrates the full research pipeline using LangGraph.

Graph:
  research_node -> write_node -> fact_check_node -> critic_node -> END

The supervisor tracks agent activity via a shared event log,
which is used for the live SSE stream in the UI.
"""
import uuid
import datetime
from typing import TypedDict
from langgraph.graph import StateGraph, END
from app.core.researcher import research
from app.core.writer import write_report
from app.core.fact_checker import fact_check
from app.core.critic import critique

# ── In-memory task store ────────────────────────────────────────────────────
_tasks: dict[str, dict] = {}


def _new_task(topic: str) -> str:
    task_id = str(uuid.uuid4())[:8]
    _tasks[task_id] = {
        "task_id": task_id,
        "topic": topic,
        "status": "running",
        "events": [],
        "result": None,
        "created_at": datetime.datetime.now().isoformat(),
    }
    return task_id


def _log(task_id: str, agent: str, message: str, data: dict = None):
    event = {
        "timestamp": datetime.datetime.now().isoformat(),
        "agent": agent,
        "message": message,
        "data": data or {},
    }
    if task_id in _tasks:
        _tasks[task_id]["events"].append(event)


def get_task(task_id: str) -> dict | None:
    return _tasks.get(task_id)


# ── State ───────────────────────────────────────────────────────────────────

class ResearchState(TypedDict):
    task_id: str
    topic: str
    research_result: dict
    write_result: dict
    fact_check_result: dict
    critic_result: dict


# ── Nodes ────────────────────────────────────────────────────────────────────

def research_node(state: ResearchState) -> dict:
    _log(state["task_id"], "researcher", f"Searching for: {state['topic']}")
    result = research(state["topic"])
    _log(state["task_id"], "researcher", "Research complete",
         {"sources": len(result["sources"]), "summary_len": len(result["summary"])})
    return {"research_result": result}


def write_node(state: ResearchState) -> dict:
    _log(state["task_id"], "writer", "Writing structured report...")
    r = state["research_result"]
    result = write_report(state["topic"], r["summary"], r["sources"])
    _log(state["task_id"], "writer", "Report drafted",
         {"length": len(result["report"])})
    return {"write_result": result}


def fact_check_node(state: ResearchState) -> dict:
    _log(state["task_id"], "fact_checker", "Verifying claims...")
    result = fact_check(
        state["write_result"]["report"],
        state["research_result"]["summary"],
    )
    _log(state["task_id"], "fact_checker",
         f"Fact check done — confidence: {result['confidence']}",
         {"issues": len(result["issues"])})
    return {"fact_check_result": result}


def critic_node(state: ResearchState) -> dict:
    _log(state["task_id"], "critic", "Reviewing report quality...")
    confidence = state["fact_check_result"].get("confidence", 1.0)
    result = critique(state["topic"], state["write_result"]["report"], confidence)
    _log(state["task_id"], "critic",
         f"Critique done — overall: {result['overall']}/5")
    return {"critic_result": result}


# ── Graph ────────────────────────────────────────────────────────────────────

def _build_graph():
    g = StateGraph(ResearchState)
    g.add_node("research", research_node)
    g.add_node("write", write_node)
    g.add_node("fact_check", fact_check_node)
    g.add_node("critic", critic_node)
    g.set_entry_point("research")
    g.add_edge("research", "write")
    g.add_edge("write", "fact_check")
    g.add_edge("fact_check", "critic")
    g.add_edge("critic", END)
    return g.compile()


_graph = None


def run_research(topic: str) -> dict:
    """Run the full multi-agent research pipeline synchronously."""
    global _graph
    if _graph is None:
        _graph = _build_graph()

    task_id = _new_task(topic)
    _log(task_id, "supervisor", f"Starting research on: {topic}")

    try:
        result = _graph.invoke({
            "task_id": task_id,
            "topic": topic,
            "research_result": {},
            "write_result": {},
            "fact_check_result": {},
            "critic_result": {},
        })

        final = {
            "task_id": task_id,
            "topic": topic,
            "status": "complete",
            "report": result["write_result"]["report"],
            "sources": result["research_result"]["sources"],
            "fact_check": result["fact_check_result"],
            "critique": result["critic_result"],
            "events": _tasks[task_id]["events"],
        }
        _tasks[task_id]["status"] = "complete"
        _tasks[task_id]["result"] = final
        return final

    except Exception as e:
        _tasks[task_id]["status"] = "error"
        _log(task_id, "supervisor", f"Pipeline failed: {e}")
        return {"task_id": task_id, "status": "error", "error": str(e),
                "events": _tasks[task_id]["events"]}
