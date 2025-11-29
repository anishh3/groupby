"""
Autonomous AI agent for monitoring and managing deals
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.database import SessionLocal
from app.models import (
    Deal, DealStatus,
    UserIntent, IntentStatus,
    SettlementEvent, SettlementStatus,
    RefundEvent, RefundStatus, RefundReason
)
from app.services.aptos_client import aptos_client
from langchain.llms.base import LLM
from langchain.callbacks.manager import CallbackManagerForLLMRun
from typing import Any

logger = logging.getLogger(__name__)


class SimpleLLM(LLM):
    """Simple mock LLM for decision making"""
    
    def _call(
        self,
        prompt: str,
        stop: Optional[List[str]] = None,
        run_manager: Optional[CallbackManagerForLLMRun] = None,
        **kwargs: Any,
    ) -> str:
        """Mock LLM call - returns structured decision"""
        # For MVP, we use simple rule-based logic
        # In production, this would call OpenAI/Anthropic API
        if "settle" in prompt.lower() and "threshold" in prompt.lower():
            return "SETTLE"
        elif "refund" in prompt.lower() and "expired" in prompt.lower():
            return "REFUND"
        return "MONITOR"
    
    @property
    def _llm_type(self) -> str:
        return "simple_mock"


class DealMonitorAgent:
    """Autonomous agent that monitors deals and makes decisions"""
    
    def __init__(self):
        self.running = False
        self.llm = SimpleLLM()
        self.monitor_interval = 10  # seconds
        
    async def start(self):
        """Start the monitoring agent"""
        self.running = True
        logger.info("Deal Monitor Agent started")
        
        while self.running:
            try:
                await self.monitor_cycle()
                await asyncio.sleep(self.monitor_interval)
            except Exception as e:
                logger.error(f"Error in monitor cycle: {e}", exc_info=True)
                await asyncio.sleep(self.monitor_interval)
    
    async def stop(self):
        """Stop the monitoring agent"""
        self.running = False
        logger.info("Deal Monitor Agent stopped")
    
    async def monitor_cycle(self):
        """Single monitoring cycle"""
        db = SessionLocal()
        try:
            # Get all active deals
            active_deals = db.query(Deal).filter(
                Deal.status.in_([DealStatus.ACTIVE, DealStatus.THRESHOLD_MET])
            ).all()
            
            logger.info(f"Monitoring {len(active_deals)} active deals")
            
            for deal in active_deals:
                await self.process_deal(deal, db)
                
        finally:
            db.close()
    
    async def process_deal(self, deal: Deal, db: Session):
        """Process a single deal and make decisions"""
        logger.info(f"Processing deal {deal.id}: {deal.product_name}")
        
        # Get committed user intents
        committed_intents = db.query(UserIntent).filter(
            and_(
                UserIntent.deal_id == deal.id,
                UserIntent.status == IntentStatus.COMMITTED
            )
        ).all()
        
        # Update deal current_count from database
        new_count = len(committed_intents)
        if deal.current_count != new_count:
            deal.current_count = new_count
            db.commit()
            db.refresh(deal)
        
        # Decision 1: Check if threshold is met
        if deal.threshold_met() and deal.status == DealStatus.ACTIVE:
            logger.info(f"Deal {deal.id}: Threshold met! Settling...")
            await self.settle_deal(deal, committed_intents, db)
        
        # Decision 2: Check if deal expired
        elif deal.is_expired() and deal.status in [DealStatus.ACTIVE, DealStatus.THRESHOLD_MET]:
            logger.info(f"Deal {deal.id}: Expired! Processing refunds...")
            await self.refund_expired_deal(deal, committed_intents, db)
        
        # Decision 3: Update status if threshold met but not settled
        elif deal.threshold_met() and deal.status == DealStatus.ACTIVE:
            deal.status = DealStatus.THRESHOLD_MET
            db.commit()
            logger.info(f"Deal {deal.id}: Status updated to THRESHOLD_MET")
        
        db.commit()
    
    async def settle_deal(self, deal: Deal, intents: List[UserIntent], db: Session):
        """Settle a deal when threshold is met"""
        try:
            # Prepare participant data
            participants = [
                {
                    "user_address": intent.user_address,
                    "amount": intent.amount,
                    "quantity": intent.quantity
                }
                for intent in intents
            ]
            
            total_amount = sum(intent.amount for intent in intents)
            
            # Use AI to make decision (with logging)
            decision_prompt = f"""
            Deal {deal.id} has met its threshold:
            - Product: {deal.product_name}
            - Participants: {len(participants)}
            - Total amount: {total_amount}
            - Threshold: {deal.threshold}
            
            Should we settle this deal? Respond with SETTLE, REFUND, or MONITOR.
            """
            
            ai_decision = self.llm._call(decision_prompt)
            logger.info(f"AI Decision for deal {deal.id}: {ai_decision}")
            logger.info(f"Decision reasoning: {decision_prompt}")
            
            if ai_decision == "SETTLE":
                # Submit settlement to blockchain
                settlement_result = await aptos_client.submit_settlement(
                    deal_id=deal.id,
                    participants=participants,
                    total_amount=total_amount,
                    contract_address=deal.contract_address
                )
                
                # Create settlement event
                settlement_event = SettlementEvent(
                    deal_id=deal.id,
                    total_amount=total_amount,
                    participant_count=len(participants),
                    currency=deal.currency,
                    status=SettlementStatus.COMPLETED if settlement_result.get("success") else SettlementStatus.FAILED,
                    transaction_hash=settlement_result.get("transaction_hash"),
                    block_number=settlement_result.get("block_number"),
                    gas_used=settlement_result.get("gas_used")
                )
                db.add(settlement_event)
                
                # Update deal status
                deal.status = DealStatus.SETTLED
                deal.transaction_hash = settlement_result.get("transaction_hash")
                
                # Update user intents
                for intent in intents:
                    intent.status = IntentStatus.SETTLED
                    intent.settlement_transaction_hash = settlement_result.get("transaction_hash")
                
                db.commit()
                logger.info(f"Deal {deal.id} settled successfully. TX: {settlement_result.get('transaction_hash')}")
            else:
                logger.info(f"AI decided not to settle deal {deal.id}: {ai_decision}")
                
        except Exception as e:
            logger.error(f"Error settling deal {deal.id}: {e}", exc_info=True)
            db.rollback()
    
    async def refund_expired_deal(self, deal: Deal, intents: List[UserIntent], db: Session):
        """Refund users when deal expires"""
        try:
            # Use AI to make decision
            decision_prompt = f"""
            Deal {deal.id} has expired:
            - Product: {deal.product_name}
            - Participants: {len(intents)}
            - Expired at: {deal.expires_at}
            
            Should we refund all participants? Respond with REFUND or MONITOR.
            """
            
            ai_decision = self.llm._call(decision_prompt)
            logger.info(f"AI Decision for expired deal {deal.id}: {ai_decision}")
            logger.info(f"Decision reasoning: {decision_prompt}")
            
            if ai_decision == "REFUND":
                # Process refunds for all committed intents
                for intent in intents:
                    if intent.status == IntentStatus.COMMITTED:
                        # Submit refund to blockchain
                        refund_result = await aptos_client.submit_refund(
                            user_intent_id=intent.id,
                            deal_id=deal.id,
                            user_address=intent.user_address,
                            amount=intent.amount,
                            reason=RefundReason.DEAL_EXPIRED.value,
                            contract_address=deal.contract_address
                        )
                        
                        # Create refund event
                        refund_event = RefundEvent(
                            user_intent_id=intent.id,
                            deal_id=deal.id,
                            amount=intent.amount,
                            currency=intent.currency,
                            reason=RefundReason.DEAL_EXPIRED,
                            status=RefundStatus.COMPLETED if refund_result.get("success") else RefundStatus.FAILED,
                            transaction_hash=refund_result.get("transaction_hash"),
                            block_number=refund_result.get("block_number")
                        )
                        db.add(refund_event)
                        
                        # Update user intent
                        intent.status = IntentStatus.REFUNDED
                        
                        logger.info(f"Refunded {intent.amount} to {intent.user_address} for deal {deal.id}")
                
                # Update deal status
                deal.status = DealStatus.EXPIRED
                db.commit()
                logger.info(f"Deal {deal.id} expired and all refunds processed")
            else:
                logger.info(f"AI decided not to refund expired deal {deal.id}: {ai_decision}")
                
        except Exception as e:
            logger.error(f"Error refunding expired deal {deal.id}: {e}", exc_info=True)
            db.rollback()


# Global agent instance
deal_monitor_agent = DealMonitorAgent()

