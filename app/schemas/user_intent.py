"""
Pydantic schemas for UserIntent
"""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.user_intent import IntentStatus


class UserIntentCreate(BaseModel):
    """Schema for creating a user intent (soft intent)"""
    deal_id: str = Field(..., min_length=1)
    user_address: str = Field(..., min_length=1, max_length=255)
    user_email: Optional[str] = Field(None, max_length=255)
    user_name: Optional[str] = Field(None, max_length=255)
    quantity: int = Field(1, gt=0)
    source: Optional[str] = Field(None, max_length=50)
    source_metadata: Optional[str] = Field(None, max_length=500)


class UserIntentCommit(BaseModel):
    """Schema for committing money (hard intent)"""
    user_intent_id: str = Field(..., min_length=1)
    commitment_transaction_hash: Optional[str] = Field(None, max_length=255)


class UserIntentResponse(BaseModel):
    """Schema for user intent response"""
    id: str
    deal_id: str
    user_address: str
    user_email: Optional[str]
    user_name: Optional[str]
    quantity: int
    amount: float
    currency: str
    status: IntentStatus
    source: Optional[str]
    source_metadata: Optional[str]
    commitment_transaction_hash: Optional[str]
    settlement_transaction_hash: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}

