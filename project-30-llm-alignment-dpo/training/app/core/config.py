from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SERVICE_NAME: str = "DPO Training Service"
    SERVICE_VERSION: str = "1.0.0"
    BASE_MODEL: str = "TinyLlama/TinyLlama-1.1B-Chat-v1.0"
    SFT_ADAPTER_PATH: str = "outputs/sft-adapter"
    DPO_ADAPTER_PATH: str = "outputs/dpo-adapter"
    OLLAMA_MODEL: str = "llama3.2"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    HF_DATASET: str = "Anthropic/hh-rlhf"
    NUM_SAMPLES: int = 500
    LORA_RANK: int = 8
    LORA_ALPHA: int = 16
    LEARNING_RATE: float = 2e-4
    NUM_EPOCHS: int = 1
    FEEDBACK_DIR: str = "data"
    # When true, human preference pairs are prepended to the HF DPO dataset
    USE_FEEDBACK_FOR_DPO: bool = True

    class Config:
        env_file = ".env"


settings = Settings()
