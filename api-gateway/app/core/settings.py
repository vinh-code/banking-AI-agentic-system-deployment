"""
settings.py — Backend (API Gateway) configuration.
"""
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class Settings(BaseSettings):
    # Ollama / LLM (for Draft Node — response generation)
    ollama_base_url: str = "http://localhost:11434"
    llm_model: str = "gpt-oss:20b"

    # Intent Service gRPC connection
    intent_service_host: str = "intent-service"
    intent_service_port: int = 50051

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = Settings()
