"""
server.py
---------
gRPC server entry point for the Intent Service.
Listens on GRPC_PORT (default: 50051) and implements IntentRecognizer RPC.
"""

import sys
import logging
from concurrent import futures

import grpc

# Generated gRPC stubs (created by 'make' from intent_service.proto)
import intent_service_pb2
import intent_service_pb2_grpc

from app.core.settings import settings
from app.clients.finetuned_client import FinetunedClient
from app.nodes.intent_node import IntentNode

logging.basicConfig(
    level=logging.INFO,
    stream=sys.stdout,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


class IntentServiceServicer(intent_service_pb2_grpc.IntentServiceServicer):
    """Implements the IntentService gRPC service."""

    def __init__(self):
        finetuned_client = FinetunedClient(base_url=settings.finetuned_base_url)
        self.intent_node = IntentNode(finetuned_client=finetuned_client)
        logger.info(
            f"[IntentServiceServicer] Initialized. "
            f"Finetuned server: {settings.finetuned_base_url}"
        )

    def IntentRecognizer(
        self,
        request: intent_service_pb2.IntentRequest,
        context: grpc.ServicerContext,
    ) -> intent_service_pb2.IntentResponse:
        """
        Classify the intent of a customer message.

        Args:
            request: IntentRequest with 'message' field.
            context: gRPC service context.

        Returns:
            IntentResponse with intent, confidence, and reason.
        """
        logger.info(f"[IntentRecognizer] message='{request.message[:80]}...'")

        try:
            result = self.intent_node.run(request.message)
            return intent_service_pb2.IntentResponse(
                intent=result.intent,
                confidence=result.confidence,
                reason=result.reason,
            )
        except Exception as e:
            logger.error(f"[IntentRecognizer] Error: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(str(e))
            return intent_service_pb2.IntentResponse(
                intent="general_inquiry",
                confidence=0.0,
                reason=f"Error: {e}",
            )


def serve() -> None:
    """Start the gRPC server."""
    port = settings.grpc_port
    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10),
        options=[
            ("grpc.max_send_message_length", 10 * 1024 * 1024),
            ("grpc.max_receive_message_length", 10 * 1024 * 1024),
        ],
    )
    intent_service_pb2_grpc.add_IntentServiceServicer_to_server(
        IntentServiceServicer(), server
    )
    server.add_insecure_port(f"[::]:{port}")
    server.start()
    logger.info(f"[IntentService] gRPC server started on port {port}")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()
