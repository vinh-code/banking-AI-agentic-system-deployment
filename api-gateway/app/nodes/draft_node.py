"""
Draft Node — calls gpt-oss:20b via Ollama to generate a customer reply.
"""

import logging
from app.clients.base import BaseLLMClient
from app.core.schemas import (
    IntentResult, PriorityResult, PolicyResult, DraftResult,
)

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a professional banking customer support agent. Your responses must be:
- Polite and empathetic
- Clear and concise (2-4 sentences)
- Action-oriented (tell the customer exactly what to do next)
- Professional in tone

If you need more information from the customer to resolve their issue, list the specific information needed."""

USER_PROMPT_TEMPLATE = """A customer has contacted us with the following message:
"{customer_message}"

Analysis:
- Detected Intent: {intent}
- Priority Level: {priority} ({priority_reason})
- Relevant Policy: {policy_content}
- Suggested Action: {policy_action}

Please draft a professional response to the customer. If any information is missing to fully resolve the issue, list what additional details are needed.

Format your response as:
REPLY: [your draft response to the customer]
MISSING_INFO: [comma-separated list of missing information, or "none"]"""


class DraftNode:
    def __init__(self, ollama_client: BaseLLMClient):
        self.client = ollama_client

    def run(
        self,
        message: str,
        intent: IntentResult,
        priority: PriorityResult,
        policy: PolicyResult,
    ) -> DraftResult:
        prompt = USER_PROMPT_TEMPLATE.format(
            customer_message=message,
            intent=intent.intent,
            priority=priority.level,
            priority_reason=priority.reason,
            policy_content=policy.policy_text,
            policy_action=policy.suggested_action,
        )

        raw = self.client.generate(prompt, system_prompt=SYSTEM_PROMPT)
        logger.info(f"[DraftNode] raw_response (first 200 chars): {raw[:200]}")

        draft_reply, missing_info = self._parse_response(raw)
        return DraftResult(draft_reply=draft_reply, missing_info=missing_info)

    @staticmethod
    def _parse_response(raw: str) -> tuple[str, list[str]]:
        """Extract REPLY and MISSING_INFO from model output."""
        draft_reply = ""
        missing_info: list[str] = []

        lines = raw.splitlines()
        in_reply = False
        reply_lines: list[str] = []

        for line in lines:
            if line.upper().startswith("REPLY:"):
                in_reply = True
                reply_lines.append(line[len("REPLY:"):].strip())
            elif line.upper().startswith("MISSING_INFO:"):
                in_reply = False
                mi_raw = line[len("MISSING_INFO:"):].strip()
                if mi_raw.lower() not in ("none", "n/a", ""):
                    missing_info = [x.strip() for x in mi_raw.split(",") if x.strip()]
            elif in_reply:
                reply_lines.append(line)

        draft_reply = " ".join(reply_lines).strip()

        # Fallback: if no REPLY: tag found, use entire raw response
        if not draft_reply:
            draft_reply = raw.strip()

        return draft_reply, missing_info
