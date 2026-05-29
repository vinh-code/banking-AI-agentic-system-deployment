"""
schemas.py
----------
Pydantic schemas for the Intent Service.
"""

from pydantic import BaseModel


class IntentResult(BaseModel):
    """Result returned by intent classification."""
    intent: str
    confidence: float = 0.0
    reason: str = ""
