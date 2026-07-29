"""RAG pipeline instrumented with Langfuse tracing."""
import time
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.llms import Ollama
from app.core.config import settings
from app.core.tracer import start_trace

_embeddings = None
_vectorstore = None


def _get_embeddings():
    global _embeddings
    if _embeddings is None:
        _embeddings = HuggingFaceEmbeddings(model_name=settings.EMBED_MODEL)
    return _embeddings


def ingest(text: str, doc_name: str) -> dict:
    global _vectorstore
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = splitter.split_text(text)
    emb = _get_embeddings()
    if _vectorstore is None:
        _vectorstore = FAISS.from_texts(chunks, emb,
                                        metadatas=[{"source": doc_name}] * len(chunks))
    else:
        _vectorstore.add_texts(chunks, metadatas=[{"source": doc_name}] * len(chunks))
    return {"chunks_added": len(chunks)}


def ask(question: str, session_id: str = "default") -> dict:
    trace = start_trace("rag-ask", user_id=session_id)
    t0 = time.time()

    # Retrieval span
    ret_span = trace.span(name="retrieval", input={"query": question})
    docs = _vectorstore.similarity_search_with_score(question, k=settings.TOP_K) \
        if _vectorstore else []
    chunks = [{"text": d.page_content, "score": float(s)} for d, s in docs]
    ret_span.end(output={"chunks": len(chunks)})

    # LLM span
    context = "\n".join(c["text"] for c in chunks)
    prompt = f"Context:\n{context}\n\nQuestion: {question}\nAnswer:"
    llm_span = trace.span(name="llm-generation", input={"prompt_len": len(prompt)})
    llm = Ollama(model=settings.OLLAMA_MODEL, base_url=settings.OLLAMA_BASE_URL)
    answer = llm.invoke(prompt) if chunks else "No documents loaded."
    latency = round((time.time() - t0) * 1000)
    llm_span.end(output={"answer_len": len(answer), "latency_ms": latency})

    trace.update(output={"answer": answer})
    return {"answer": answer, "sources": chunks,
            "trace_id": trace.id, "latency_ms": latency}
