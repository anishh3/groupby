"""
UserIntent model - represents a user's intent to participate in a deal
"""

from sqlalchemy import Column, String, Float, Enum, ForeignKey, Integer
from sqlalchemy.orm import relationship
import enum
from app.models.base import BaseModel


class IntentStatus(str, enum.Enum):
    """User intent status enumeration"""
    PENDING = "pending"
    COMMITTED = "committed"
    SETTLED = "settled"
    REFUNDED = "refunded"
    CANCELLED = "cancelled"


class UserIntent(BaseModel):
    """UserIntent model for tracking user participation"""
    
    __tablename__ = "user_intents"
    
    # Foreign keys
    deal_id = Column(
        String(36),  # UUID as string for SQLite compatibility
        ForeignKey("deals.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # User information
    user_address = Column(String(255), nullable=False, index=True)
    user_email = Column(String(255), nullable=True)
    user_name = Column(String(255), nullable=True)
    
    # Intent details
    quantity = Column(Integer, default=1, nullable=False)
    amount = Column(Float, nullable=False)  # Total amount user is committing
    currency = Column(String(10), default="APT", nullable=False)
    
    # Status
    status = Column(
        Enum(IntentStatus),
        default=IntentStatus.PENDING,
        nullable=False,
        index=True
    )
    
    # Source tracking (for AI aggregation)
    source = Column(String(50), nullable=True)  # e.g., "dapp", "extension", "social"
    source_metadata = Column(String(500), nullable=True)  # JSON string for additional source info
    
    # On-chain information
    commitment_transaction_hash = Column(String(255), nullable=True)
    settlement_transaction_hash = Column(String(255), nullable=True)
    
    # Relationships
    deal = relationship("Deal", back_populates="user_intents")
    refund_events = relationship("RefundEvent", back_populates="user_intent", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<UserIntent(id={self.id}, user={self.user_address}, deal_id={self.deal_id}, status={self.status})>"

