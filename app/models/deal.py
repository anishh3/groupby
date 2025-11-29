"""
Deal model - represents a group-buying deal
"""

from sqlalchemy import Column, String, Integer, Float, DateTime, Enum, Text, ForeignKey
from sqlalchemy.orm import relationship
import enum
from datetime import datetime, timedelta
from app.models.base import BaseModel


class DealStatus(str, enum.Enum):
    """Deal status enumeration"""
    DRAFT = "draft"
    ACTIVE = "active"
    THRESHOLD_MET = "threshold_met"
    SETTLED = "settled"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


class Deal(BaseModel):
    """Deal model for group-buying offers"""
    
    __tablename__ = "deals"
    
    # Vendor information
    vendor_address = Column(String(255), nullable=False, index=True)
    vendor_name = Column(String(255), nullable=True)
    
    # Product information
    product_name = Column(String(255), nullable=False)
    product_description = Column(Text, nullable=True)
    product_image_url = Column(String(500), nullable=True)
    product_category = Column(String(100), nullable=True)
    
    # Pricing
    original_price = Column(Float, nullable=False)
    discounted_price = Column(Float, nullable=False)
    currency = Column(String(10), default="APT", nullable=False)
    
    # Group buying parameters
    threshold = Column(Integer, nullable=False, default=5)  # Minimum participants
    current_count = Column(Integer, default=0, nullable=False)  # Current participants
    max_participants = Column(Integer, nullable=True)  # Optional max limit
    
    # Status and timing
    status = Column(
        Enum(DealStatus),
        default=DealStatus.DRAFT,
        nullable=False,
        index=True
    )
    expires_at = Column(DateTime(timezone=True), nullable=True, index=True)
    
    # On-chain information
    contract_address = Column(String(255), nullable=True)
    transaction_hash = Column(String(255), nullable=True)
    
    # Relationships
    user_intents = relationship("UserIntent", back_populates="deal", cascade="all, delete-orphan")
    settlement_events = relationship("SettlementEvent", back_populates="deal", cascade="all, delete-orphan")
    refund_events = relationship("RefundEvent", back_populates="deal", cascade="all, delete-orphan")
    
    def is_expired(self) -> bool:
        """Check if deal has expired"""
        if self.expires_at is None:
            return False
        return datetime.utcnow() > self.expires_at
    
    def threshold_met(self) -> bool:
        """Check if threshold has been met"""
        return self.current_count >= self.threshold
    
    def __repr__(self):
        return f"<Deal(id={self.id}, product={self.product_name}, status={self.status})>"

