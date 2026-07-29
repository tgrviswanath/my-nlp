from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SERVICE_NAME: str = "LLM Observability Service"
    SERVICE_VERSION: str = "1.0.0"
    OLLAMA_MODEL: str = "llama3.2"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    EMBED_MODEL: str = "all-MiniLM-L6-v2"
    LANGFUSE_PUBLIC_KEY: str = ""
    LANGFUSE_SECRET_KEY: str = ""
    LANGFUSE_HOST: str = "http://localhost:3001"
    TOP_K: int = 4

    class Config:
        env_file = ".env"


settings = Settings()
