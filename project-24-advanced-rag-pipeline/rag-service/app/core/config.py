from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SERVICE_NAME: str = "Advanced RAG Pipeline Service"
    SERVICE_VERSION: str = "1.2.0"
    SERVICE_PORT: int = 8001
    EMBED_MODEL: str = "all-MiniLM-L6-v2"
    OLLAMA_MODEL: str = "llama3.2"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    TOP_K: int = 5
    USE_HYDE: bool = True
    # Dense store: "chroma" (default, production-style) | "faiss" (legacy)
    VECTOR_BACKEND: str = "chroma"
    CHROMA_COLLECTION: str = "rag_chunks"
    # Disk root for Chroma + BM25 side files
    INDEX_DIR: str = "indexes"

    class Config:
        env_file = ".env"


settings = Settings()
