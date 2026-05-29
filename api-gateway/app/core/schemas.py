from pydantic import BaseModel
from typing import Literal, Optional, List


# ── Request ──────────────────────────────────────────────────────────────────

class CustomerRequest(BaseModel):
    message: str

    class Config:
        json_schema_extra = {
            "example": {
                "message": "I lost my debit card and someone might be using it"
            }
        }


# ── Node Outputs ──────────────────────────────────────────────────────────────

class IntentResult(BaseModel):
    intent: str
    confidence: float = 0.0
    reason: str = ""


class PriorityResult(BaseModel):
    level: Literal["low", "medium", "high"]
    reason: str


class PolicyResult(BaseModel):
    title: str
    policy_text: str
    source: str
    suggested_action: str


class DraftResult(BaseModel):
    draft_reply: str
    missing_info: List[str] = []


class ValidationResult(BaseModel):
    is_valid: bool
    issues: List[str] = []


class RoutingResult(BaseModel):
    action: Literal["reply", "ask_more", "escalate"]
    reason: str


# ── Workflow Trace ────────────────────────────────────────────────────────────

class WorkflowTrace(BaseModel):
    intent: IntentResult
    priority: PriorityResult
    policy: PolicyResult
    draft: DraftResult
    validation: ValidationResult
    routing: RoutingResult


# ── Final Response ────────────────────────────────────────────────────────────

class AgentResponse(BaseModel):
    final_action: Literal["reply", "ask_more", "escalate"]
    final_reply: Optional[str] = None
    trace: WorkflowTrace

    class Config:
        json_schema_extra = {
            "example": {
                "final_action": "reply",
                "final_reply": "Dear customer, we have blocked your card immediately...",
                "trace": {}
            }
        }


# ── Config Response ───────────────────────────────────────────────────────────

class ConfigResponse(BaseModel):
    ollama_base_url: str
    llm_model: str
    intent_service_host: str
    intent_service_port: int
