"""
Decision service - Business logic layer for analyst decisions.
"""
from typing import List
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.decision import Decision, DecisionCreate
from app.models.common import TransactionStatus, DecisionType
from app.db.repositories.decision_repository import DecisionRepository
from app.db.repositories.transaction_repository import TransactionRepository


class DecisionService:
    """Service layer for decision operations."""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.decision_repository = DecisionRepository(db)
        self.transaction_repository = TransactionRepository(db)
    
    async def create_decision(
        self,
        decision_data: DecisionCreate
    ) -> Decision:
        """
        Create a new analyst decision and update transaction status.
        
        Args:
            decision_data: Decision data to create
            
        Returns:
            Created decision
        """
        # Create the decision
        decision = await self.decision_repository.create(decision_data)
        
        # Update transaction status based on decision
        new_status = self._get_transaction_status_from_decision(decision_data.decision)
        await self.transaction_repository.update_status(
            decision_data.transaction_id,
            new_status
        )
        
        return decision
    
    async def get_decisions_by_transaction(
        self,
        transaction_id: str
    ) -> List[Decision]:
        """
        Get all decisions for a transaction.
        
        Args:
            transaction_id: Transaction identifier
            
        Returns:
            List of decisions
        """
        return await self.decision_repository.get_by_transaction(transaction_id)
    
    async def get_decisions_by_analyst(
        self,
        analyst_id: str,
        limit: int = 50
    ) -> List[Decision]:
        """
        Get decisions made by an analyst.
        
        Args:
            analyst_id: Analyst identifier
            limit: Maximum number of decisions
            
        Returns:
            List of analyst's decisions
        """
        return await self.decision_repository.get_by_analyst(analyst_id, limit)
    
    async def get_recent_decisions(self, limit: int = 100) -> List[Decision]:
        """
        Get recent decisions across all analysts.
        
        Args:
            limit: Maximum number of decisions
            
        Returns:
            List of recent decisions
        """
        return await self.decision_repository.get_recent_decisions(limit)
    
    def _get_transaction_status_from_decision(self, decision_type: str) -> str:
        """
        Map decision type to transaction status.
        
        Args:
            decision_type: The decision made (approve/deny/escalate)
            
        Returns:
            Corresponding transaction status
        """
        if decision_type == DecisionType.APPROVE:
            return TransactionStatus.APPROVED
        elif decision_type == DecisionType.DENY:
            return TransactionStatus.DENIED
        else:  # escalate
            return TransactionStatus.FLAGGED
