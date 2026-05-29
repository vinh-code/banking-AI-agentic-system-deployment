"""
Validation Node — quality-checks the draft response before routing.
"""

import re
import logging
from app.core.schemas import DraftResult, IntentResult, PriorityResult, ValidationResult

logger = logging.getLogger(__name__)

# Regex patterns for sensitive data leakage
_CARD_NUMBER_RE = re.compile(r"\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b")
_CVV_RE = re.compile(r"\bCVV[:\s]*\d{3,4}\b", re.IGNORECASE)
_PASSWORD_RE = re.compile(r"\bpassword[:\s]+\S+", re.IGNORECASE)


class ValidationNode:
    MIN_WORD_COUNT = 20
    ESCALATION_KEYWORDS = ["escalat", "team", "specialist", "supervisor", "agent", "human"]

    def run(
        self,
        draft: DraftResult,
        intent: IntentResult,
        priority: PriorityResult,
    ) -> ValidationResult:
        issues: list[str] = []
        reply = draft.draft_reply

        # 1. Length check
        if len(reply.split()) < self.MIN_WORD_COUNT:
            issues.append("Response too short (< 20 words)")

        # 2. High-priority escalation mention
        if priority.level == "high":
            if not any(kw in reply.lower() for kw in self.ESCALATION_KEYWORDS):
                issues.append(
                    "High-priority case: response should mention escalation or specialist team"
                )

        # 3. Sensitive data leakage
        if _CARD_NUMBER_RE.search(reply):
            issues.append("Response may contain a card number — security risk")
        if _CVV_RE.search(reply):
            issues.append("Response may contain CVV — security risk")
        if _PASSWORD_RE.search(reply):
            issues.append("Response may contain a password — security risk")

        # 4. Empty / placeholder check
        if not reply or reply.lower() in ("none", "n/a", ""):
            issues.append("Draft reply is empty or placeholder")

        is_valid = len(issues) == 0
        logger.info(f"[ValidationNode] is_valid={is_valid} | issues={issues}")
        return ValidationResult(is_valid=is_valid, issues=issues)
