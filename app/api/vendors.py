"""
API endpoints for vendors
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from datetime import datetime, timedelta

from app.database import get_db
from app.models import Deal, DealStatus, UserIntent, IntentStatus
from app.schemas.deal import DealCreate, DealResponse, DealAnalytics, VendorDealsResponse

router = APIRouter(prefix="/vendors", tags=["vendors"])


@router.post("/deals", response_model=DealResponse, status_code=status.HTTP_201_CREATED)
async def create_deal(deal_data: DealCreate, db: Session = Depends(get_db)):
    """
    Create a new deal
    """
    try:
        # Calculate expiration time
        expires_at = None
        if deal_data.expires_in_hours:
            expires_at = datetime.utcnow() + timedelta(hours=deal_data.expires_in_hours)
        
        # Create deal
        deal = Deal(
            vendor_address=deal_data.vendor_address,
            vendor_name=deal_data.vendor_name,
            product_name=deal_data.product_name,
            product_description=deal_data.product_description,
            product_image_url=deal_data.product_image_url,
            product_category=deal_data.product_category,
            original_price=deal_data.original_price,
            discounted_price=deal_data.discounted_price,
            currency=deal_data.currency,
            threshold=deal_data.threshold,
            max_participants=deal_data.max_participants,
            status=DealStatus.ACTIVE,
            expires_at=expires_at,
            contract_address=deal_data.contract_address,
            current_count=0
        )
        
        db.add(deal)
        db.commit()
        db.refresh(deal)
        
        return DealResponse.model_validate(deal)
        
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to create deal: {str(e)}"
        )


@router.get("/deals", response_model=VendorDealsResponse)
async def get_vendor_deals(
    vendor_address: str,
    status_filter: Optional[DealStatus] = None,
    db: Session = Depends(get_db)
):
    """
    Get all deals for a vendor
    """
    try:
        from app.models.user_intent import UserIntent, IntentStatus
        
        query = db.query(Deal).filter(Deal.vendor_address == vendor_address)
        
        if status_filter:
            query = query.filter(Deal.status == status_filter)
        
        deals = query.order_by(Deal.created_at.desc()).all()
        
        # Refresh current_count for each deal from database
        for deal in deals:
            committed_count = db.query(UserIntent).filter(
                UserIntent.deal_id == deal.id,
                UserIntent.status == IntentStatus.COMMITTED
            ).count()
            
            if deal.current_count != committed_count:
                deal.current_count = committed_count
                db.commit()
                db.refresh(deal)
        
        return VendorDealsResponse(
            deals=[DealResponse.model_validate(deal) for deal in deals],
            total=len(deals)
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch deals: {str(e)}"
        )


@router.get("/deals/{deal_id}", response_model=DealResponse)
async def get_deal(deal_id: str, db: Session = Depends(get_db)):
    """
    Get a specific deal by ID
    """
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    
    if not deal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Deal with id {deal_id} not found"
        )
    
    return DealResponse.model_validate(deal)


@router.get("/deals/{deal_id}/analytics", response_model=DealAnalytics)
async def get_deal_analytics(deal_id: str, db: Session = Depends(get_db)):
    """
    Get analytics for a specific deal
    """
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    
    if not deal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Deal with id {deal_id} not found"
        )
    
    # Get all intents for this deal
    all_intents = db.query(UserIntent).filter(UserIntent.deal_id == deal_id).all()
    committed_intents = [i for i in all_intents if i.status == IntentStatus.COMMITTED]
    pending_intents = [i for i in all_intents if i.status == IntentStatus.PENDING]
    
    # Calculate totals
    total_committed_amount = sum(intent.amount for intent in committed_intents)
    
    # Calculate progress
    progress_percentage = (deal.current_count / deal.threshold * 100) if deal.threshold > 0 else 0
    
    # Calculate time remaining
    time_remaining_hours = None
    if deal.expires_at:
        remaining = deal.expires_at - datetime.utcnow()
        if remaining.total_seconds() > 0:
            time_remaining_hours = remaining.total_seconds() / 3600
    
    # Get participant details
    participants = [
        {
            "user_address": intent.user_address,
            "user_name": intent.user_name,
            "quantity": intent.quantity,
            "amount": intent.amount,
            "status": intent.status.value,
            "created_at": intent.created_at.isoformat()
        }
        for intent in committed_intents
    ]
    
    return DealAnalytics(
        deal_id=deal.id,
        product_name=deal.product_name,
        status=deal.status,
        total_intents=len(all_intents),
        committed_intents=len(committed_intents),
        pending_intents=len(pending_intents),
        total_committed_amount=total_committed_amount,
        progress_percentage=min(progress_percentage, 100.0),
        time_remaining_hours=time_remaining_hours,
        participants=participants
    )

