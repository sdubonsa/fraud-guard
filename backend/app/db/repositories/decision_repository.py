"""
Decision repository for database operations.
"""
from typing import List, Optional
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.decision import Decision, DecisionCreate


class DecisionRepository:
    """Repository for decision CRUD operations."""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db.decisions
    
    async def create(self, decision: DecisionCreate) -> Decision:
        """
        Create a new decision.
        
        Args:
            decision: Decision data to create
            
        Returns:
            Created decision
        """
        decision_dict = decision.model_dump(by_alias=True)
        result = await self.collection.insert_one(decision_dict)
        
        created_decision = await self.collection.find_one({"_id": result.inserted_id})
        return Decision(**created_decision)
    
    async def get_by_transaction(self, transaction_id: str) -> List[Decision]:
        """
        Get all decisions for a transaction.
        
        Args:
            transaction_id: Transaction identifier
            
        Returns:
            List of decisions for the transaction
        """
        cursor = self.collection.find(
            {"transaction_id": transaction_id}
        ).sort("timestamp", -1)
        
        decisions = await cursor.to_list(length=None)
        return [Decision(**d) for d in decisions]
    
    async def get_by_analyst(
        self,
        analyst_id: str,
        limit: int = 50
    ) -> List[Decision]:
        """
        Get decisions made by an analyst.
        
        Args:
            analyst_id: Analyst identifier
            limit: Maximum number of decisions to return
            
        Returns:
            List of analyst's decisions
        """
        cursor = self.collection.find(
            {"analyst_id": analyst_id}
        ).sort("timestamp", -1).limit(limit)
        
        decisions = await cursor.to_list(length=limit)
        return [Decision(**d) for d in decisions]
    
    async def get_recent_decisions(self, limit: int = 100) -> List[Decision]:
        """
        Get recent decisions across all analysts.
        
        Args:
            limit: Maximum number of decisions to return
            
        Returns:
            List of recent decisions
        """
        cursor = self.collection.find().sort("timestamp", -1).limit(limit)
        decisions = await cursor.to_list(length=limit)
        return [Decision(**d) for d in decisions]
    
    async def count_by_analyst(self, analyst_id: str) -> int:
        """
        Count decisions made by an analyst.
        
        Args:
            analyst_id: Analyst identifier
            
        Returns:
            Count of decisions
        """
        return await self.collection.count_documents({"analyst_id": analyst_id})
