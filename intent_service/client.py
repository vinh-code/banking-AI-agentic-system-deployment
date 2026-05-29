"""
client.py
---------
Test gRPC client for the Intent Service.

Usage:
    python client.py "I lost my card"
    python client.py "What is the exchange rate?" localhost 50051
"""

import sys
import grpc

# Generated gRPC stubs
import intent_service_pb2
import intent_service_pb2_grpc


def test_intent(
    message: str,
    host: str = "localhost",
    port: int = 50051,
) -> intent_service_pb2.IntentResponse:
    """Send a test request to the Intent Service."""
    channel = grpc.insecure_channel(f"{host}:{port}")
    stub = intent_service_pb2_grpc.IntentServiceStub(channel)
    request = intent_service_pb2.IntentRequest(message=message)

    try:
        response = stub.IntentRecognizer(request)
        print(f"\n{'='*50}")
        print(f"  Message    : {message}")
        print(f"  Intent     : {response.intent}")
        print(f"  Confidence : {response.confidence:.4f}")
        print(f"  Reason     : {response.reason}")
        print(f"{'='*50}")
        return response
    except grpc.RpcError as e:
        print(f"gRPC Error: {e.code()} — {e.details()}")
        sys.exit(1)


if __name__ == "__main__":
    msg  = sys.argv[1] if len(sys.argv) > 1 else "I lost my card"
    host = sys.argv[2] if len(sys.argv) > 2 else "localhost"
    port = int(sys.argv[3]) if len(sys.argv) > 3 else 50051
    test_intent(msg, host, port)
