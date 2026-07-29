from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SERVICE_NAME: str = "Multimodal Document AI"
    SERVICE_VERSION: str = "1.0.0"
    OLLAMA_MODEL: str = "llama3.2"
    VISION_MODEL: str = "llava"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    EMBED_MODEL: str = "all-MiniLM-L6-v2"
    TOP_K: int = 4

    class Config:
        env_file = ".env"


settings = Settings()
