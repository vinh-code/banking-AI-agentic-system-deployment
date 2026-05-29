"""
Router Node — decides the final action: reply / ask_more / escalate.
"""

import logging
from app.core.schemas import PriorityResult, ValidationResult, DraftResult, RoutingResult

logger = logging.getLogger(__name__)


class RouterNode:
    def run(
        self,
        priority: PriorityResult,
        validation: ValidationResult,
        draft: DraftResult,
    ) -> RoutingResult:
        # Rule 1: High priority → always escalate to human
        if priority.level == "high":
            reason = "High-priority case requires immediate human review."
            logger.info(f"[RouterNode] action=escalate | {reason}")
            return RoutingResult(action="escalate", reason=reason)

        # Rule 2: Draft failed validation → ask for more info
        if not validation.is_valid:
            reason = f"Validation issues: {', '.join(validation.issues)}"
            logger.info(f"[RouterNode] action=ask_more | {reason}")
            return RoutingResult(action="ask_more", reason=reason)

        # Rule 3: Model indicated missing info → ask for more info
        if draft.missing_info:
            reason = f"Missing information needed: {', '.join(draft.missing_info)}"
            logger.info(f"[RouterNode] action=ask_more | {reason}")
            return RoutingResult(action="ask_more", reason=reason)

        # Rule 4: All good → send reply
        reason = "Response validated and ready to send to customer."
        logger.info(f"[RouterNode] action=reply | {reason}")
        return RoutingResult(action="reply", reason=reason)
