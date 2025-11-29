"""
Pydantic schemas for Deal
"""

from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime
from app.models.deal import DealStatus


class DealCreate(BaseModel):
    """Schema for creating a deal"""
    vendor_address: str = Field(..., min_length=1, max_length=255)
    vendor_name: Optional[str] = Field(None, max_length=255)
    product_name: str = Field(..., min_length=1, max_length=255)
    product_description: Optional[str] = None
    product_image_url: Optional[str] = Field(None, max_length=500)
    product_category: Optional[str] = Field(None, max_length=100)
    original_price: float = Field(..., gt=0)
    discounted_price: float = Field(..., gt=0)
    currency: str = Field(default="APT", max_length=10)
    threshold: int = Field(..., gt=0)
    max_participants: Optional[int] = Field(None, gt=0)
    expires_in_hours: Optional[int] = Field(24, gt=0)
    contract_address: Optional[str] = Field(None, max_length=255)
    
    @validator('discounted_price')
    def discounted_must_be_less(cls, v, values):
        if 'original_price' in values and v >= values['original_price']:
            raise ValueError('Discounted price must be less than original price')
        return v
    
    @validator('threshold')
    def threshold_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('Threshold must be greater than 0')
        return v


class DealResponse(BaseModel):
    """Schema for deal response"""
    id: str
    vendor_address: str
    vendor_name: Optional[str]
    product_name: str
    product_description: Optional[str]
    product_image_url: Optional[str]
    product_category: Optional[str]
    original_price: float
    discounted_price: float
    currency: str
    threshold: int
    current_count: int
    max_participants: Optional[int]
    status: DealStatus
    expires_at: Optional[datetime]
    contract_address: Optional[str]
    transaction_hash: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


class DealAnalytics(BaseModel):
    """Schema for deal analytics"""
    deal_id: str
    product_name: str
    status: DealStatus
    total_intents: int
    committed_intents: int
    pending_intents: int
    total_committed_amount: float
    progress_percentage: float
    time_remaining_hours: Optional[float]
    participants: list


class VendorDealsResponse(BaseModel):
    """Schema for vendor's deals list"""
    deals: list[DealResponse]
    total: int

