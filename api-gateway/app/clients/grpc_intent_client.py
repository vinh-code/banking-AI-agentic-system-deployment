"""
grpc_intent_client.py
---------------------
gRPC client for the Intent Service.
"""

import logging
import grpc
from app.clients.intent_grpc import intent_service_pb2, intent_service_pb2_grpc

logger = logging.getLogger(__name__)


class GrpcIntentClient:
    """gRPC client that calls IntentService.IntentRecognizer."""

    def __init__(self, host: str, port: int):
        """
        Args:
            host: Hostname of the Intent Service (e.g., 'intent-service').
            port: gRPC port (default: 50051).
        """
        self.address = f"{host}:{port}"
        self.channel = grpc.insecure_channel(
            self.address,
            options=[
                ("grpc.max_send_message_length", 10 * 1024 * 1024),
                ("grpc.max_receive_message_length", 10 * 1024 * 1024),
            ],
        )
        self.stub = intent_service_pb2_grpc.IntentServiceStub(self.channel)
        logger.info(f"[GrpcIntentClient] Connected to {self.address}")

    def classify(self, message: str) -> tuple:
        """
        Call IntentRecognizer RPC.

        Args:
            message: Customer query string.

        Returns:
            Tuple of (intent: str, confidence: float, reason: str).

        Raises:
            grpc.RpcError: If the gRPC call fails.
        """
        request = intent_service_pb2.IntentRequest(message=message)
        try:
            response = self.stub.IntentRecognizer(request)
            logger.info(
                f"[GrpcIntentClient] intent='{response.intent}' "
                f"confidence={response.confidence:.2f}"
            )
            return response.intent, response.confidence, response.reason
        except grpc.RpcError as e:
            logger.error(f"[GrpcIntentClient] gRPC error: {e.code()} — {e.details()}")
            raise

    def close(self):
        """Close the gRPC channel."""
        self.channel.close()
