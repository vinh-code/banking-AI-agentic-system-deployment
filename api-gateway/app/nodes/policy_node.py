"""
Policy Node — looks up the relevant bank policy for a given intent.
"""

import logging
from app.core.schemas import IntentResult, PolicyResult
from app.data.policies import POLICIES, DEFAULT_POLICY

logger = logging.getLogger(__name__)


class PolicyNode:
    def run(self, intent: IntentResult) -> PolicyResult:
        policy = POLICIES.get(intent.intent, DEFAULT_POLICY)

        logger.info(
            f"[PolicyNode] intent='{intent.intent}' | "
            f"policy='{policy['title']}'"
        )

        return PolicyResult(
            title=policy["title"],
            policy_text=policy["content"],
            source="policies.py" if intent.intent in POLICIES else "default",
            suggested_action=policy["action"],
        )
