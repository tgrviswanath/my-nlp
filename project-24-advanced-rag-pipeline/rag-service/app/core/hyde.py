"""
HyDE - Hypothetical Document Embeddings.

Key idea: Instead of embedding the question (short, query-like),
ask the LLM to generate a hypothetical answer document, then embed THAT.
This closes the gap between query style and document style text.

Steps:
  1. LLM generates a hypothetical answer to the question
  2. Embed the hypothetical answer (not the original question)
  3. Use that embedding to search FAISS
  4. Return real documents that are similar to the hypothetical answer
"""
import ollama
from app.core.store import dense_search
from app.core.config import settings


def generate_hypothetical_doc(question: str) -> str:
    """Ask the LLM to write a short hypothetical answer paragraph."""
    prompt = (
        f"Write a short, factual paragraph (3-5 sentences) that directly answers "
        f"the following question. Do not mention you are generating a hypothetical document.\n\n"
        f"Question: {question}\n\nAnswer:"
    )
    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.3, "num_predict": 150},
        )
        return resp["message"]["content"].strip()
    except Exception as e:
        # Fallback: use the question as-is
        return question


def hyde_search(question: str, top_k: int = None) -> dict:
    """
    Retrieve using HyDE:
      1. Generate hypothetical document
      2. Search using hypothetical document embedding
    Returns retrieved chunks + the hypothetical document for transparency.
    """
    k = top_k or settings.TOP_K
    hypothetical_doc = generate_hypothetical_doc(question)

    # Search using the hypothetical document instead of the raw question
    results = dense_search(hypothetical_doc, top_k=k)
    for r in results:
        r["method"] = "hyde"

    return {
        "hypothetical_doc": hypothetical_doc,
        "results": results,
    }
