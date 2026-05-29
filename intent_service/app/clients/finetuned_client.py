"""
finetuned_client.py
-------------------
HTTP client to call the finetuned model server (Lab 2 — Llama 3.1 + LoRA)
running on Google Colab via Pinggy tunnel.

The server exposes:
    GET  /health  → {"status": "ok"}
    POST /predict → {"intent": str, "confidence": float}
"""

import logging
import requests
from app.core.schemas import IntentResult

logger = logging.getLogger(__name__)


class FinetunedClient:
    """HTTP client for the finetuned intent classification server."""

    def __init__(self, base_url: str, timeout: int = 120):
        """
        Args:
            base_url: Base URL of the finetuned server (e.g., https://xxxxx.a.free.pinggy.link)
            timeout:  Request timeout in seconds.
        """
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        logger.info(f"[FinetunedClient] Initialized with base_url={self.base_url}")

    def predict(self, message: str) -> IntentResult:
        """
        Call POST /predict on the finetuned server.

        Args:
            message: Customer query string.

        Returns:
            IntentResult with intent, confidence, and reason.

        Raises:
            RuntimeError: If the HTTP request fails.
        """
        url = f"{self.base_url}/predict"
        payload = {"message": message}

        try:
            response = requests.post(url, json=payload, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()

            intent = data.get("intent", "general_inquiry")
            confidence = float(data.get("confidence", 0.0))
            reason = f"Finetuned model (Llama 3.1 LoRA) classified as '{intent}' with confidence {confidence:.2f}"

            logger.info(f"[FinetunedClient] intent='{intent}' confidence={confidence:.2f}")
            return IntentResult(intent=intent, confidence=confidence, reason=reason)

        except requests.exceptions.Timeout:
            logger.error(f"[FinetunedClient] Request timed out after {self.timeout}s")
            raise RuntimeError(f"Finetuned server timed out after {self.timeout}s")
        except requests.exceptions.ConnectionError as e:
            logger.error(f"[FinetunedClient] Connection error: {e}")
            raise RuntimeError(f"Cannot connect to finetuned server at {self.base_url}: {e}")
        except requests.exceptions.HTTPError as e:
            logger.error(f"[FinetunedClient] HTTP error: {e}")
            raise RuntimeError(f"Finetuned server returned error: {e}")

    def health_check(self) -> bool:
        """Check if the finetuned server is reachable."""
        try:
            resp = requests.get(f"{self.base_url}/health", timeout=10)
            return resp.status_code == 200
        except Exception as e:
            logger.warning(f"[FinetunedClient] Health check failed: {e}")
            return False
