"""
Tool definitions for the ReAct agent.

Each tool has:
  - a Python function
  - a human description
  - a JSON Schema (function-calling style) used in structured prompts
"""
from __future__ import annotations

import datetime
import json
import math
from typing import Any


def web_search(query: str) -> str:
    """Search the web using DuckDuckGo (no API key needed)."""
    try:
        from duckduckgo_search import DDGS

        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
        if not results:
            return "No results found."
        return "\n\n".join(
            f"[{r['title']}]\n{r['body']}\nSource: {r['href']}" for r in results
        )
    except Exception as e:
        return f"Web search failed: {e}"


def calculator(expression: str) -> str:
    """Safely evaluate a math expression. Example: '2 ** 10 + sqrt(16)'"""
    try:
        allowed = {k: v for k, v in math.__dict__.items() if not k.startswith("_")}
        allowed.update({"abs": abs, "round": round, "pow": pow})
        result = eval(expression, {"__builtins__": {}}, allowed)  # noqa: S307
        return str(result)
    except Exception as e:
        return f"Calculation error: {e}"


def document_lookup(query: str) -> str:
    """Search the loaded document knowledge base using semantic similarity."""
    from app.core.knowledge import search as kb_search

    chunks = kb_search(query, top_k=3)
    if not chunks:
        return (
            "No documents loaded. Use the /api/v1/agent/docs endpoint to add documents."
        )
    return "\n\n---\n\n".join(
        f"[Score: {c['score']:.2f}] {c['text']}" for c in chunks
    )


def get_current_date(_: str = "") -> str:
    """Return the current date and time."""
    now = datetime.datetime.now()
    return now.strftime("%A, %B %d, %Y at %H:%M:%S")


def summarize(text: str) -> str:
    """Return a brief summary of a long text using the first 3 sentences."""
    sentences = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
    summary = ". ".join(sentences[:3])
    return summary + "." if summary else text[:300]


# name -> (fn, description, json_schema parameters object)
TOOLS: dict[str, tuple] = {
    "web_search": (
        web_search,
        "Search the web for current information.",
        {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"},
            },
            "required": ["query"],
        },
    ),
    "calculator": (
        calculator,
        "Evaluate a math expression safely.",
        {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Math expression, e.g. '2**16' or 'sqrt(1764)'",
                },
            },
            "required": ["expression"],
        },
    ),
    "document_lookup": (
        document_lookup,
        "Search loaded documents for relevant information.",
        {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Question or topic"},
            },
            "required": ["query"],
        },
    ),
    "get_current_date": (
        get_current_date,
        "Get the current date and time.",
        {
            "type": "object",
            "properties": {},
            "required": [],
        },
    ),
    "summarize": (
        summarize,
        "Summarize a long text into key points.",
        {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text to summarize"},
            },
            "required": ["text"],
        },
    ),
}


def get_tool_schemas() -> list[dict]:
    """OpenAI-style function definitions for structured tool calling."""
    schemas = []
    for name, (_, desc, params) in TOOLS.items():
        schemas.append(
            {
                "type": "function",
                "function": {
                    "name": name,
                    "description": desc,
                    "parameters": params,
                },
            }
        )
    return schemas


def get_tool_descriptions() -> str:
    """Human-readable tool list (includes JSON schemas)."""
    lines = []
    for name, (_, desc, params) in TOOLS.items():
        lines.append(f"- {name}: {desc}")
        lines.append(f"  parameters: {json.dumps(params)}")
    return "\n".join(lines)


def _args_to_input(name: str, args: Any) -> str:
    """Map structured JSON args onto the string each tool expects."""
    if args is None:
        return ""
    if isinstance(args, str):
        # May already be a JSON string or a plain value
        try:
            args = json.loads(args)
        except json.JSONDecodeError:
            return args

    if not isinstance(args, dict):
        return str(args)

    if name == "web_search":
        return str(args.get("query", ""))
    if name == "calculator":
        return str(args.get("expression", ""))
    if name == "document_lookup":
        return str(args.get("query", ""))
    if name == "get_current_date":
        return ""
    if name == "summarize":
        return str(args.get("text", ""))
    # Fallback: first string value or whole JSON
    for v in args.values():
        if isinstance(v, str):
            return v
    return json.dumps(args)


def run_tool(name: str, input_str: str = "", arguments: Any = None) -> str:
    """
    Execute a tool by name.

    Prefer structured `arguments` (dict/JSON) when provided; otherwise use
    the legacy plain-string `input_str`.
    """
    if name not in TOOLS:
        return f"Unknown tool '{name}'. Available: {list(TOOLS.keys())}"
    fn, _, _ = TOOLS[name]
    if arguments is not None:
        payload = _args_to_input(name, arguments)
    else:
        payload = input_str
    return fn(payload)
