"""
API endpoints for users
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import logging
import hashlib

from app.database import get_db
from app.models import Deal, DealStatus, UserIntent, IntentStatus
from app.models.settlement_event import SettlementEvent, SettlementStatus
from app.schemas.deal import DealResponse
from app.schemas.user_intent import (
    UserIntentCreate,
    UserIntentCommit,
    UserIntentResponse
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/users", tags=["users"])

# In-memory wallet balances for MVP (in production, this would be on-chain)
wallet_balances = {}

def get_wallet_balance(wallet_address: str) -> float:
    """Get wallet balance (simulated for MVP)"""
    if wallet_address not in wallet_balances:
        # Initialize with $1000 for new wallets
        wallet_balances[wallet_address] = 1000.0
    return wallet_balances[wallet_address]

def deduct_from_wallet(wallet_address: str, amount: float) -> bool:
    """Deduct amount from wallet (simulated for MVP)"""
    balance = get_wallet_balance(wallet_address)
    if balance >= amount:
        wallet_balances[wallet_address] = balance - amount
        logger.info(f"Deducted ${amount:.2f} from wallet {wallet_address[:10]}... New balance: ${wallet_balances[wallet_address]:.2f}")
        return True
    logger.warning(f"Insufficient balance for wallet {wallet_address[:10]}... Balance: ${balance:.2f}, Required: ${amount:.2f}")
    return False

async def settle_deal_on_threshold(deal: Deal, db: Session):
    """Settle a deal when threshold is met - deduct money from all participants"""
    try:
        logger.info(f"=== THRESHOLD MET for Deal {deal.id}: {deal.product_name} ===")
        logger.info(f"Participants: {deal.current_count}/{deal.threshold}")
        
        # Get all committed intents for this deal
        committed_intents = db.query(UserIntent).filter(
            UserIntent.deal_id == deal.id,
            UserIntent.status == IntentStatus.COMMITTED
        ).all()
        
        total_amount = 0.0
        successful_deductions = 0
        
        # Deduct money from each participant's wallet
        for intent in committed_intents:
            logger.info(f"Processing payment for user {intent.user_address[:10]}... Amount: ${intent.amount:.2f}")
            
            # Deduct from wallet
            if deduct_from_wallet(intent.user_address, intent.amount):
                intent.status = IntentStatus.SETTLED
                total_amount += intent.amount
                successful_deductions += 1
                logger.info(f"✓ Payment successful for {intent.user_name or intent.user_address[:10]}")
            else:
                # Mark as failed if insufficient balance
                intent.status = IntentStatus.CANCELLED
                logger.warning(f"✗ Payment failed for {intent.user_name or intent.user_address[:10]} - Insufficient balance")
        
        # Create settlement event
        tx_hash = hashlib.sha256(f"{deal.id}{datetime.utcnow().isoformat()}".encode()).hexdigest()[:64]
        
        settlement_event = SettlementEvent(
            deal_id=deal.id,
            total_amount=total_amount,
            participant_count=successful_deductions,
            currency=deal.currency,
            status=SettlementStatus.COMPLETED,
            transaction_hash=f"0x{tx_hash}",
            block_number=12345678,  # Simulated block number
            gas_used=21000.0  # Simulated gas
        )
        db.add(settlement_event)
        
        # Update deal status
        deal.status = DealStatus.SETTLED
        deal.transaction_hash = f"0x{tx_hash}"
        
        db.commit()
        
        logger.info(f"=== DEAL SETTLED ===")
        logger.info(f"Deal ID: {deal.id}")
        logger.info(f"Product: {deal.product_name}")
        logger.info(f"Total Amount Collected: ${total_amount:.2f}")
        logger.info(f"Successful Payments: {successful_deductions}/{len(committed_intents)}")
        logger.info(f"Transaction Hash: 0x{tx_hash}")
        logger.info(f"=====================")
        
        return True
        
    except Exception as e:
        logger.error(f"Error settling deal {deal.id}: {e}", exc_info=True)
        db.rollback()
        return False


@router.post("/intents", response_model=UserIntentResponse, status_code=status.HTTP_201_CREATED)
async def join_deal(intent_data: UserIntentCreate, db: Session = Depends(get_db)):
    """
    Join a deal.
    For MVP we treat this as a committed (paid) intent so that
    progress bars and counts update immediately after joining.
    """
    try:
        # Verify deal exists and is active
        deal = db.query(Deal).filter(Deal.id == intent_data.deal_id).first()
        
        if not deal:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Deal with id {intent_data.deal_id} not found"
            )
        
        if deal.status not in [DealStatus.ACTIVE, DealStatus.THRESHOLD_MET]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Deal is not active. Current status: {deal.status.value}"
            )
        
        if deal.is_expired():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Deal has expired"
            )
        
        # Check if max participants reached
        if deal.max_participants and deal.current_count >= deal.max_participants:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Deal has reached maximum participants"
            )
        
        # Calculate amount
        amount = deal.discounted_price * intent_data.quantity
        
        # Check if user already has an intent for this deal
        # Check by both user_address AND user_email to prevent duplicates
        from sqlalchemy import or_
        existing_intent = db.query(UserIntent).filter(
            UserIntent.deal_id == intent_data.deal_id,
            or_(
                UserIntent.user_address == intent_data.user_address,
                UserIntent.user_email == intent_data.user_email
            )
        ).first()
        
        if existing_intent:
            # User already joined this deal - return error
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="You have already joined this deal. Check 'My Orders' to view your commitment."
            )
        
        # Create new intent as COMMITTED for MVP (no separate commit step)
        intent = UserIntent(
            deal_id=intent_data.deal_id,
            user_address=intent_data.user_address,
            user_email=intent_data.user_email,
            user_name=intent_data.user_name,
            quantity=intent_data.quantity,
            amount=amount,
            currency=deal.currency,
            status=IntentStatus.COMMITTED,
            source=intent_data.source,
            source_metadata=intent_data.source_metadata,
        )

        db.add(intent)
        db.commit()
        db.refresh(intent)

        # Update deal current_count based on all committed intents
        committed_count = (
            db.query(UserIntent)
            .filter(
                UserIntent.deal_id == deal.id,
                UserIntent.status == IntentStatus.COMMITTED,
            )
            .count()
        )
        deal.current_count = committed_count
        db.commit()
        db.refresh(deal)
        
        # Check if threshold is met - trigger automatic settlement
        if deal.current_count >= deal.threshold and deal.status == DealStatus.ACTIVE:
            await settle_deal_on_threshold(deal, db)

        return UserIntentResponse.model_validate(intent)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to join deal: {str(e)}"
        )


@router.post("/intents/{intent_id}/commit", response_model=UserIntentResponse)
async def commit_money(
    intent_id: str,
    commit_data: UserIntentCommit,
    db: Session = Depends(get_db)
):
    """
    Commit money to a deal (hard intent - money committed)
    """
    try:
        intent = db.query(UserIntent).filter(UserIntent.id == intent_id).first()
        
        if not intent:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User intent with id {intent_id} not found"
            )
        
        if intent.status != IntentStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Intent is not in PENDING status. Current status: {intent.status.value}"
            )
        
        # Verify deal is still active
        deal = db.query(Deal).filter(Deal.id == intent.deal_id).first()
        
        if not deal or deal.status not in [DealStatus.ACTIVE, DealStatus.THRESHOLD_MET]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Deal is not active"
            )
        
        if deal.is_expired():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Deal has expired"
            )
        
        # Update intent to committed
        intent.status = IntentStatus.COMMITTED
        intent.commitment_transaction_hash = commit_data.commitment_transaction_hash
        
        # Update deal count from database
        committed_count = db.query(UserIntent).filter(
            UserIntent.deal_id == deal.id,
            UserIntent.status == IntentStatus.COMMITTED
        ).count()
        
        deal.current_count = committed_count
        
        db.commit()
        db.refresh(intent)
        db.refresh(deal)
        
        return UserIntentResponse.model_validate(intent)
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to commit money: {str(e)}"
        )


@router.get("/deals", response_model=List[DealResponse])
async def list_deals(
    status_filter: Optional[DealStatus] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    List all available deals
    """
    try:
        query = db.query(Deal)
        
        if status_filter:
            query = query.filter(Deal.status == status_filter)
        else:
            # Default to active deals
            query = query.filter(Deal.status == DealStatus.ACTIVE)
        
        if category:
            query = query.filter(Deal.product_category == category)
        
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
        
        return [DealResponse.model_validate(deal) for deal in deals]
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch deals: {str(e)}"
        )


@router.get("/deals/{deal_id}", response_model=DealResponse)
async def get_deal_details(deal_id: str, db: Session = Depends(get_db)):
    """
    Get detailed information about a deal
    """
    deal = db.query(Deal).filter(Deal.id == deal_id).first()
    
    if not deal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Deal with id {deal_id} not found"
        )
    
    return DealResponse.model_validate(deal)


@router.get("/intents", response_model=List[UserIntentResponse])
async def get_user_intents(
    user_address: str,
    deal_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    Get user's intent history
    """
    try:
        query = db.query(UserIntent).filter(UserIntent.user_address == user_address)
        
        if deal_id:
            query = query.filter(UserIntent.deal_id == deal_id)
        
        intents = query.order_by(UserIntent.created_at.desc()).all()
        
        return [UserIntentResponse.model_validate(intent) for intent in intents]
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to fetch user intents: {str(e)}"
        )


@router.get("/intents/{intent_id}", response_model=UserIntentResponse)
async def get_intent_details(intent_id: str, db: Session = Depends(get_db)):
    """
    Get details of a specific intent
    """
    intent = db.query(UserIntent).filter(UserIntent.id == intent_id).first()
    
    if not intent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User intent with id {intent_id} not found"
        )
    
    return UserIntentResponse.model_validate(intent)


@router.get("/wallet/{wallet_address}")
async def get_wallet_info(wallet_address: str):
    """
    Get wallet balance (simulated for MVP)
    """
    balance = get_wallet_balance(wallet_address)
    return {
        "wallet_address": wallet_address,
        "balance": balance,
        "currency": "USD"
    }


@router.get("/settlements")
async def get_settlements(db: Session = Depends(get_db)):
    """
    Get all settlement events
    """
    settlements = db.query(SettlementEvent).order_by(SettlementEvent.created_at.desc()).all()
    return [
        {
            "id": s.id,
            "deal_id": s.deal_id,
            "total_amount": s.total_amount,
            "participant_count": s.participant_count,
            "status": s.status.value,
            "transaction_hash": s.transaction_hash,
            "created_at": s.created_at.isoformat() if s.created_at else None
        }
        for s in settlements
    ]

