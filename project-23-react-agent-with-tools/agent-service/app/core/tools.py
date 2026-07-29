"""
Tool definitions for the ReAct agent.
Each tool is a plain function that takes a string input and returns a string.
The agent decides which tool to call based on the query.
"""
import math
import datetime
from app.core.knowledge import search as kb_search


def web_search(query: str) -> str:
    """Search the web using DuckDuckGo (no API key needed)."""
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=3))
        if not results:
            return "No results found."
        return "\n\n".join(
            f"[{r['title']}]\n{r['body']}\nSource: {r['href']}"
            for r in results
        )
    except Exception as e:
        return f"Web search failed: {e}"


def calculator(expression: str) -> str:
    """Safely evaluate a math expression. Example: '2 ** 10 + sqrt(16)'"""
    try:
        # Allow only safe math operations
        allowed = {k: v for k, v in math.__dict__.items() if not k.startswith("_")}
        allowed.update({"abs": abs, "round": round, "pow": pow})
        result = eval(expression, {"__builtins__": {}}, allowed)  # noqa: S307
        return str(result)
    except Exception as e:
        return f"Calculation error: {e}"


def document_lookup(query: str) -> str:
    """Search the loaded document knowledge base using semantic similarity."""
    chunks = kb_search(query, top_k=3)
    if not chunks:
        return "No documents loaded. Use the /api/v1/agent/docs endpoint to add documents."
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


# Tool registry — name: (function, description)
TOOLS = {
    "web_search": (
        web_search,
        "Search the web for current information. Input: search query string."
    ),
    "calculator": (
        calculator,
        "Evaluate math expressions. Input: expression like '2**10' or 'sqrt(144)'."
    ),
    "document_lookup": (
        document_lookup,
        "Search loaded documents for relevant information. Input: question or topic."
    ),
    "get_current_date": (
        get_current_date,
        "Get the current date and time. Input: empty string."
    ),
    "summarize": (
        summarize,
        "Summarize a long text into key points. Input: the text to summarize."
    ),
}


def run_tool(name: str, input_str: str) -> str:
    """Execute a tool by name and return its output."""
    if name not in TOOLS:
        return f"Unknown tool '{name}'. Available: {list(TOOLS.keys())}"
    fn, _ = TOOLS[name]
    return fn(input_str)


def get_tool_descriptions() -> str:
    """Return formatted tool descriptions for the LLM prompt."""
    lines = []
    for name, (_, desc) in TOOLS.items():
        lines.append(f"- {name}: {desc}")
    return "\n".join(lines)
