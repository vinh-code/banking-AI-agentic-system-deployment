"""
BankingAgentOrchestrator — wires all 6 nodes into a sequential pipeline.

Intent detection is now delegated to the Intent Service via gRPC.
All other nodes remain identical to the monolith.
"""

import logging
from app.core.schemas import AgentResponse, WorkflowTrace
from app.core.settings import settings
from app.clients.ollama_client import OllamaClient
from app.clients.grpc_intent_client import GrpcIntentClient
from app.nodes.intent_node import IntentNode
from app.nodes.priority_node import PriorityNode
from app.nodes.policy_node import PolicyNode
from app.nodes.draft_node import DraftNode
from app.nodes.validation_node import ValidationNode
from app.nodes.router_node import RouterNode

logger = logging.getLogger(__name__)


class BankingAgentOrchestrator:
    def __init__(self):
        # Ollama client — used by Draft Node for response generation
        self.ollama_client = OllamaClient(
            base_url=settings.ollama_base_url,
            model=settings.llm_model,
        )

        # gRPC client → Intent Service (finetuned Llama 3.1 LoRA on Colab)
        grpc_client = GrpcIntentClient(
            host=settings.intent_service_host,
            port=settings.intent_service_port,
        )

        # 6-node pipeline
        self.intent_node     = IntentNode(grpc_client=grpc_client)
        self.priority_node   = PriorityNode()
        self.policy_node     = PolicyNode()
        self.draft_node      = DraftNode(ollama_client=self.ollama_client)
        self.validation_node = ValidationNode()
        self.router_node     = RouterNode()

        logger.info(
            f"[Orchestrator] Initialised. "
            f"Intent Service: {settings.intent_service_host}:{settings.intent_service_port} | "
            f"Ollama: {settings.ollama_base_url}"
        )

    def process(self, message: str) -> AgentResponse:
        logger.info(f"[Orchestrator] Processing: '{message[:80]}...'")

        # ── Node 1: Intent Detection (via gRPC → Intent Service) ──────────────
        intent_result = self.intent_node.run(message)

        # ── Node 2: Priority Classification ───────────────────────────────────
        priority_result = self.priority_node.run(message, intent_result)

        # ── Node 3: Policy Retrieval ───────────────────────────────────────────
        policy_result = self.policy_node.run(intent_result)

        # ── Node 4: Draft Response (Ollama LLM) ────────────────────────────────
        draft_result = self.draft_node.run(
            message, intent_result, priority_result, policy_result
        )

        # ── Node 5: Quality Validation ─────────────────────────────────────────
        validation_result = self.validation_node.run(
            draft_result, intent_result, priority_result
        )

        # ── Node 6: Routing Decision ───────────────────────────────────────────
        routing_result = self.router_node.run(
            priority_result, validation_result, draft_result
        )

        # ── Build trace (full audit log) ───────────────────────────────────────
        trace = WorkflowTrace(
            intent=intent_result,
            priority=priority_result,
            policy=policy_result,
            draft=draft_result,
            validation=validation_result,
            routing=routing_result,
        )

        final_reply = (
            draft_result.draft_reply
            if routing_result.action == "reply"
            else None
        )

        logger.info(
            f"[Orchestrator] Done. action={routing_result.action} | "
            f"intent={intent_result.intent} | confidence={intent_result.confidence:.2f}"
        )

        return AgentResponse(
            final_action=routing_result.action,
            final_reply=final_reply,
            trace=trace,
        )
