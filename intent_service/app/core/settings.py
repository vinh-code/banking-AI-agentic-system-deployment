"""
settings.py
-----------
Configuration settings for the Intent Service.
Loaded from environment variables / .env file.
"""

from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()


class IntentSettings(BaseSettings):
    # URL of the finetuned model server on Colab (via Pinggy tunnel)
    finetuned_base_url: str = "http://localhost:8080"

    # gRPC server port
    grpc_port: int = 50051

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


settings = IntentSettings()
