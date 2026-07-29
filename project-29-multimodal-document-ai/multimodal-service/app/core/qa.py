"""Multimodal Q&A: search both text and image descriptions, answer with Ollama."""
import ollama
from app.core.indexer import search
from app.core.config import settings


def ask(question: str) -> dict:
    chunks = search(question)
    if not chunks:
        return {"answer": "No documents loaded. Please upload a document first.",
                "sources": []}
    context = "\n\n".join(
        f"[Page {c['page']} | {c['type']}]: {c['text']}" for c in chunks
    )
    prompt = (f"You are a document assistant. Answer based on the content below.\n\n"
              f"Content:\n{context}\n\nQuestion: {question}\nAnswer:")
    try:
        resp = ollama.chat(model=settings.OLLAMA_MODEL,
                           messages=[{"role": "user", "content": prompt}])
        answer = resp["message"]["content"].strip()
    except Exception:
        answer = chunks[0]["text"]
    sources = [{"page": c["page"], "type": c["type"],
                "excerpt": c["text"][:150], "score": round(c["score"], 3)}
               for c in chunks]
    return {"answer": answer, "sources": sources}
