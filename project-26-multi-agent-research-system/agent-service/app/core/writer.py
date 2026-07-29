"""
Writer Agent - takes research findings and produces a structured report.
"""
import ollama
from app.core.config import settings


def write_report(topic: str, research_summary: str, sources: list[dict]) -> dict:
    """Generate a well-structured research report from the findings."""
    source_list = "\n".join(
        f"- {s.get('title', 'Source')} ({s.get('url', '')})"
        for s in sources[:5]
    ) if sources else "No sources available."

    prompt = (
        f"Write a structured research report about: {topic}\n\n"
        f"Based on these research findings:\n{research_summary}\n\n"
        f"Format the report with:\n"
        f"1. Executive Summary (2-3 sentences)\n"
        f"2. Key Findings (3-5 bullet points)\n"
        f"3. Analysis (2-3 paragraphs)\n"
        f"4. Conclusion (1-2 sentences)\n\n"
        f"Be factual, professional, and concise."
    )
    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.3, "num_predict": 600},
        )
        report_text = resp["message"]["content"].strip()
    except Exception as e:
        report_text = f"Report generation failed: {e}\n\nResearch Summary:\n{research_summary}"

    return {
        "agent": "writer",
        "topic": topic,
        "report": report_text,
        "sources": sources,
    }
