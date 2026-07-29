"""
Agentic RAG with self-correction using LangGraph.

The agent:
  1. Retrieves chunks (hybrid search)
  2. Grades relevance — are retrieved chunks actually useful?
  3. If grade is poor, rewrites the query and retrieves again (max 2 retries)
  4. Generates final answer from best chunks

This is different from naive RAG which retrieves once blindly.
"""
from typing import TypedDict
import ollama
from langgraph.graph import StateGraph, END
from app.core.hybrid_search import hybrid_search
from app.core.reranker import rerank
from app.core.config import settings


class RAGState(TypedDict):
    question: str
    rewritten_question: str
    chunks: list[dict]
    grade: str          # "useful" | "not_useful"
    retries: int
    answer: str


# ── Nodes ──────────────────────────────────────────────────────────────────

def retrieve_node(state: RAGState) -> dict:
    q = state.get("rewritten_question") or state["question"]
    chunks = hybrid_search(q, top_k=settings.TOP_K)
    chunks = rerank(q, chunks, top_k=4)
    return {"chunks": chunks}


def grade_node(state: RAGState) -> dict:
    """Ask LLM to grade whether retrieved chunks are relevant to the question."""
    if not state["chunks"]:
        return {"grade": "not_useful"}

    context = "\n".join(c["text"][:300] for c in state["chunks"][:3])
    prompt = (
        f"Are the following text chunks useful for answering the question?\n\n"
        f"Question: {state['question']}\n\nChunks:\n{context}\n\n"
        f"Reply with ONLY 'useful' or 'not_useful'."
    )
    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0, "num_predict": 10},
        )
        grade = "useful" if "useful" in resp["message"]["content"].lower() else "not_useful"
    except Exception:
        grade = "useful"  # assume useful on error
    return {"grade": grade}


def rewrite_node(state: RAGState) -> dict:
    """Rewrite the question to improve retrieval."""
    prompt = (
        f"Rewrite the following question to make it better for document retrieval. "
        f"Make it more specific and use different vocabulary.\n\n"
        f"Original: {state['question']}\n\nRewritten question:"
    )
    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.5, "num_predict": 80},
        )
        rewritten = resp["message"]["content"].strip()
    except Exception:
        rewritten = state["question"]
    return {"rewritten_question": rewritten, "retries": state["retries"] + 1}


def generate_node(state: RAGState) -> dict:
    """Generate final answer from retrieved chunks."""
    if not state["chunks"]:
        return {"answer": "No relevant documents found. Please add documents first."}

    context = "\n\n".join(
        f"[{i+1}] {c['text']}" for i, c in enumerate(state["chunks"][:4])
    )
    prompt = (
        f"Answer the question based on the context below. "
        f"Be concise and accurate. If the context doesn't contain the answer, say so.\n\n"
        f"Context:\n{context}\n\nQuestion: {state['question']}\n\nAnswer:"
    )
    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
        )
        answer = resp["message"]["content"].strip()
    except Exception as e:
        answer = f"LLM unavailable: {e}. Best matching chunk: {state['chunks'][0]['text'][:300]}"
    return {"answer": answer}


def should_retry(state: RAGState) -> str:
    if state["grade"] == "useful" or state["retries"] >= 2:
        return "generate"
    return "rewrite"


# ── Graph ──────────────────────────────────────────────────────────────────

def build_graph():
    g = StateGraph(RAGState)
    g.add_node("retrieve", retrieve_node)
    g.add_node("grade", grade_node)
    g.add_node("rewrite", rewrite_node)
    g.add_node("generate", generate_node)
    g.set_entry_point("retrieve")
    g.add_edge("retrieve", "grade")
    g.add_conditional_edges("grade", should_retry, {"generate": "generate", "rewrite": "rewrite"})
    g.add_edge("rewrite", "retrieve")
    g.add_edge("generate", END)
    return g.compile()


_graph = None


def agentic_query(question: str) -> dict:
    global _graph
    if _graph is None:
        _graph = build_graph()

    result = _graph.invoke({
        "question": question,
        "rewritten_question": "",
        "chunks": [],
        "grade": "",
        "retries": 0,
        "answer": "",
    })
    return {
        "answer": result["answer"],
        "chunks": result["chunks"],
        "retries": result["retries"],
        "rewritten_question": result.get("rewritten_question", ""),
        "grade": result["grade"],
        "method": "agentic",
    }
