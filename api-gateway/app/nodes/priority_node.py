"""
Priority Node — rule-based classification.
Assigns low / medium / high priority based on intent and message keywords.
"""

import logging
from app.core.schemas import IntentResult, PriorityResult

logger = logging.getLogger(__name__)

HIGH_PRIORITY_INTENTS = {
    "lost_or_stolen_card", "lost_or_stolen_phone", "compromised_card",
    "card_swallowed", "pin_blocked", "terminate_account",
}

HIGH_PRIORITY_KEYWORDS = [
    "fraud", "stolen", "unauthorized", "unauthorised", "suspicious",
    "blocked", "hacked", "scam", "theft", "emergency",
]

MEDIUM_PRIORITY_INTENTS = {
    "failed_transfer", "declined_card_payment", "declined_cash_withdrawal",
    "declined_transfer", "card_not_working", "contactless_not_working",
    "transaction_charged_twice", "wrong_amount_of_cash_received",
    "balance_not_updated_after_bank_transfer",
    "transfer_not_received_by_recipient", "top_up_failed",
    "Refund_not_showing_up", "virtual_card_not_working",
    "balance_not_updated_after_cheque_or_cash_deposit",
    "direct_debit_payment_not_recognised",
}

MEDIUM_PRIORITY_KEYWORDS = [
    "not working", "failed", "declined", "wrong", "charged twice",
    "not received", "missing", "error", "issue", "problem",
]


class PriorityNode:
    def run(self, message: str, intent: IntentResult) -> PriorityResult:
        msg_lower = message.lower()

        # Check HIGH first
        if intent.intent in HIGH_PRIORITY_INTENTS:
            reason = f"Intent '{intent.intent}' is classified as high-risk."
            logger.info(f"[PriorityNode] level=high | {reason}")
            return PriorityResult(level="high", reason=reason)

        if any(kw in msg_lower for kw in HIGH_PRIORITY_KEYWORDS):
            matched = [kw for kw in HIGH_PRIORITY_KEYWORDS if kw in msg_lower]
            reason = f"Message contains high-risk keywords: {', '.join(matched)}."
            logger.info(f"[PriorityNode] level=high | {reason}")
            return PriorityResult(level="high", reason=reason)

        # Check MEDIUM
        if intent.intent in MEDIUM_PRIORITY_INTENTS:
            reason = f"Intent '{intent.intent}' relates to a transaction or service issue."
            logger.info(f"[PriorityNode] level=medium | {reason}")
            return PriorityResult(level="medium", reason=reason)

        if any(kw in msg_lower for kw in MEDIUM_PRIORITY_KEYWORDS):
            matched = [kw for kw in MEDIUM_PRIORITY_KEYWORDS if kw in msg_lower]
            reason = f"Message contains issue-related keywords: {', '.join(matched)}."
            logger.info(f"[PriorityNode] level=medium | {reason}")
            return PriorityResult(level="medium", reason=reason)

        # Default LOW
        reason = "Standard informational inquiry."
        logger.info(f"[PriorityNode] level=low | {reason}")
        return PriorityResult(level="low", reason=reason)
