from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SERVICE_NAME: str = "LLM Guardrails Service"
    SERVICE_VERSION: str = "1.0.0"
    SERVICE_PORT: int = 8001
    OLLAMA_MODEL: str = "llama3.2"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    TOXICITY_THRESHOLD: float = 0.7

    class Config:
        env_file = ".env"


settings = Settings()
