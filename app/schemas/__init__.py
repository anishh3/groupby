"""
Pydantic schemas for request/response validation
"""

from app.schemas.deal import DealCreate, DealResponse, DealAnalytics, VendorDealsResponse
from app.schemas.user_intent import UserIntentCreate, UserIntentCommit, UserIntentResponse

__all__ = [
    "DealCreate",
    "DealResponse",
    "DealAnalytics",
    "VendorDealsResponse",
    "UserIntentCreate",
    "UserIntentCommit",
    "UserIntentResponse",
]

