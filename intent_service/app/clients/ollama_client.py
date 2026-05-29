import requests
from typing import Optional
from app.clients.base import BaseLLMClient
from app.core.settings import settings


class OllamaClient(BaseLLMClient):
    """
    HTTP client for Ollama API.
    Supports the /api/chat endpoint with optional system prompt.
    Timeout is set high (120s) because gpt-oss:20b is a large model.
    """

    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        timeout: int = 120,
    ):
        self.base_url = (base_url or settings.ollama_base_url).rstrip("/")
        self.model = model or settings.llm_model
        self.timeout = timeout

    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Call Ollama /api/chat endpoint and return the assistant's reply.
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
        }

        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=self.timeout,
            )
            response.raise_for_status()
            data = response.json()
            return data["message"]["content"].strip()

        except requests.exceptions.ConnectionError as e:
            raise ConnectionError(
                f"[OllamaClient] Cannot connect to Ollama at {self.base_url}. "
                f"Make sure Ollama is running (or Pinggy tunnel is active). Error: {e}"
            )
        except requests.exceptions.Timeout:
            raise TimeoutError(
                f"[OllamaClient] Request timed out after {self.timeout}s. "
                f"The model may still be loading. Try again."
            )
        except (KeyError, ValueError) as e:
            raise ValueError(f"[OllamaClient] Unexpected response format: {e}")
