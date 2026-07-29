"""
Langfuse tracing helper.
Wraps every LLM call and retrieval step with a trace span.
"""
from langfuse import Langfuse
from app.core.config import settings

_client: Langfuse | None = None


def get_langfuse() -> Langfuse:
    global _client
    if _client is None:
        _client = Langfuse(
            public_key=settings.LANGFUSE_PUBLIC_KEY,
            secret_key=settings.LANGFUSE_SECRET_KEY,
            host=settings.LANGFUSE_HOST,
        )
    return _client


def start_trace(name: str, user_id: str = None):
    return get_langfuse().trace(name=name, user_id=user_id)


def score_trace(trace_id: str, name: str, value: float):
    get_langfuse().score(trace_id=trace_id, name=name, value=value)
