"""
RefundEvent model - represents refunds issued to users
"""

from sqlalchemy import Column, String, Float, Integer, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
import enum
from app.models.base import BaseModel


class RefundStatus(str, enum.Enum):
    """Refund status enumeration"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class RefundReason(str, enum.Enum):
    """Refund reason enumeration"""
    DEAL_EXPIRED = "deal_expired"
    DEAL_CANCELLED = "deal_cancelled"
    THRESHOLD_NOT_MET = "threshold_not_met"
    USER_REQUEST = "user_request"
    SETTLEMENT_FAILED = "settlement_failed"
    OTHER = "other"


class RefundEvent(BaseModel):
    """RefundEvent model for tracking refunds"""
    
    __tablename__ = "refund_events"
    
    # Foreign keys
    user_intent_id = Column(
        String(36),  # UUID as string for SQLite compatibility
        ForeignKey("user_intents.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    deal_id = Column(
        String(36),  # UUID as string for SQLite compatibility
        ForeignKey("deals.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Refund details
    amount = Column(Float, nullable=False)
    currency = Column(String(10), default="APT", nullable=False)
    reason = Column(
        Enum(RefundReason),
        nullable=False
    )
    reason_details = Column(Text, nullable=True)
    
    # Status
    status = Column(
        Enum(RefundStatus),
        default=RefundStatus.PENDING,
        nullable=False,
        index=True
    )
    
    # On-chain information
    transaction_hash = Column(String(255), nullable=True, index=True)
    block_number = Column(Integer, nullable=True)
    
    # Additional information
    notes = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Relationships
    user_intent = relationship("UserIntent", back_populates="refund_events")
    deal = relationship("Deal", back_populates="refund_events")
    
    def __repr__(self):
        return f"<RefundEvent(id={self.id}, user_intent_id={self.user_intent_id}, amount={self.amount}, status={self.status})>"

