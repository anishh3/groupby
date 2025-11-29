"""
SettlementEvent model - represents when a deal is settled/executed on-chain
"""

from sqlalchemy import Column, String, Float, Integer, Enum, ForeignKey, Text
from sqlalchemy.orm import relationship
import enum
from app.models.base import BaseModel


class SettlementStatus(str, enum.Enum):
    """Settlement status enumeration"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REVERTED = "reverted"


class SettlementEvent(BaseModel):
    """SettlementEvent model for tracking deal settlements"""
    
    __tablename__ = "settlement_events"
    
    # Foreign keys
    deal_id = Column(
        String(36),  # UUID as string for SQLite compatibility
        ForeignKey("deals.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Settlement details
    total_amount = Column(Float, nullable=False)
    participant_count = Column(Integer, nullable=False)
    currency = Column(String(10), default="APT", nullable=False)
    
    # Status
    status = Column(
        Enum(SettlementStatus),
        default=SettlementStatus.PENDING,
        nullable=False,
        index=True
    )
    
    # On-chain information
    transaction_hash = Column(String(255), nullable=True, unique=True, index=True)
    block_number = Column(Integer, nullable=True)
    gas_used = Column(Float, nullable=True)
    
    # Additional information
    notes = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Relationships
    deal = relationship("Deal", back_populates="settlement_events")
    
    def __repr__(self):
        return f"<SettlementEvent(id={self.id}, deal_id={self.deal_id}, status={self.status}, tx_hash={self.transaction_hash})>"

