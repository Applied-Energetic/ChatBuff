import os
from dataclasses import dataclass


@dataclass(slots=True)
class Settings:
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "ChatBuff Local")
    VERSION: str = os.getenv("VERSION", "0.2.0")
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "ollama")
    OPENAI_API_KEY: str | None = os.getenv("OPENAI_API_KEY")
    OPENAI_BASE_URL: str = os.getenv("OPENAI_BASE_URL", "http://localhost:11434/v1")
    LLM_MODEL_NAME: str = os.getenv("LLM_MODEL_NAME", "qwen2.5:3b")
    DATA_DIR: str = os.getenv("DATA_DIR", "./data")
    ANALYSIS_INTERVAL_SECONDS: int = int(os.getenv("ANALYSIS_INTERVAL_SECONDS", "10"))
    ANALYSIS_WINDOW_SECONDS: int = int(os.getenv("ANALYSIS_WINDOW_SECONDS", "300"))


settings = Settings()
