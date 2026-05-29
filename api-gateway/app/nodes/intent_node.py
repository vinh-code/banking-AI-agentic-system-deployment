"""
intent_node.py
--------------
Intent node for the Backend (API Gateway).
Delegates intent classification to the Intent Service via gRPC.
"""

import logging
from app.clients.grpc_intent_client import GrpcIntentClient
from app.core.schemas import IntentResult

logger = logging.getLogger(__name__)


class IntentNode:
    """Thin gRPC wrapper — delegates to Intent Service."""

    def __init__(self, grpc_client: GrpcIntentClient):
        self.grpc_client = grpc_client

    def run(self, message: str) -> IntentResult:
        """
        Classify the intent of a customer message via gRPC.

        Args:
            message: Customer query string.

        Returns:
            IntentResult with intent, confidence, and reason.
        """
        intent, confidence, reason = self.grpc_client.classify(message)
        logger.info(f"[IntentNode] intent='{intent}' confidence={confidence:.2f}")
        return IntentResult(intent=intent, confidence=confidence, reason=reason)
