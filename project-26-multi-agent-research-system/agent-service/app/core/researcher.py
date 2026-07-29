"""
Researcher Agent - gathers information via web search and returns findings.
"""
import ollama
from app.core.config import settings


def _web_search(query: str, max_results: int = 3) -> list[dict]:
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            return list(ddgs.text(query, max_results=max_results))
    except Exception as e:
        return [{"title": "Search failed", "body": str(e), "href": ""}]


def research(topic: str) -> dict:
    """Search the web for information about the topic and return structured findings."""
    raw_results = _web_search(topic, max_results=4)

    findings = []
    sources = []
    for r in raw_results:
        if r.get("body"):
            findings.append(f"[{r['title']}]: {r['body']}")
            sources.append({"title": r.get("title", ""), "url": r.get("href", "")})

    # Ask LLM to synthesize findings into a coherent summary
    if findings:
        combined = "\n\n".join(findings[:4])
        prompt = (
            f"Summarize the following search results about '{topic}' into "
            f"3-5 key factual points. Be concise and factual.\n\n{combined}"
        )
        try:
            resp = ollama.chat(
                model=settings.OLLAMA_MODEL,
                messages=[{"role": "user", "content": prompt}],
                options={"temperature": 0.2, "num_predict": 300},
            )
            summary = resp["message"]["content"].strip()
        except Exception as e:
            summary = "\n".join(findings[:3])
    else:
        summary = f"No search results found for '{topic}'."
        sources = []

    return {
        "agent": "researcher",
        "topic": topic,
        "summary": summary,
        "sources": sources,
        "raw_count": len(findings),
    }
