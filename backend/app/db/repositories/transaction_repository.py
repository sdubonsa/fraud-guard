"""
Transaction repository for database operations.
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.transaction import Transaction, TransactionCreate, TransactionUpdate
from app.models.common import TransactionStatus


class TransactionRepository:
    """Repository for transaction CRUD operations."""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.collection = db.transactions
    
    async def create(self, transaction: TransactionCreate) -> Transaction:
        """
        Create a new transaction.
        
        Args:
            transaction: Transaction data to create
            
        Returns:
            Created transaction
        """
        transaction_dict = transaction.model_dump(by_alias=True)
        result = await self.collection.insert_one(transaction_dict)
        
        created_transaction = await self.collection.find_one({"_id": result.inserted_id})
        return Transaction(**created_transaction)
    
    async def get_by_id(self, transaction_id: str) -> Optional[Transaction]:
        """
        Get transaction by ID.
        
        Args:
            transaction_id: Unique transaction identifier
            
        Returns:
            Transaction if found, None otherwise
        """
        transaction = await self.collection.find_one({"transaction_id": transaction_id})
        return Transaction(**transaction) if transaction else None
    
    async def get_flagged_transactions(
        self,
        limit: int = 50,
        skip: int = 0
    ) -> List[Transaction]:
        """
        Get all flagged transactions for analyst review.
        
        Args:
            limit: Maximum number of transactions to return
            skip: Number of transactions to skip (pagination)
            
        Returns:
            List of flagged transactions
        """
        cursor = self.collection.find(
            {"status": TransactionStatus.FLAGGED}
        ).sort("flagged_at", -1).skip(skip).limit(limit)
        
        transactions = await cursor.to_list(length=limit)
        return [Transaction(**t) for t in transactions]
    
    async def get_by_user(
        self,
        user_id: str,
        limit: int = 20
    ) -> List[Transaction]:
        """
        Get transactions by user ID.
        
        Args:
            user_id: User identifier
            limit: Maximum number of transactions to return
            
        Returns:
            List of user's transactions
        """
        cursor = self.collection.find(
            {"user_id": user_id}
        ).sort("timestamp", -1).limit(limit)
        
        transactions = await cursor.to_list(length=limit)
        return [Transaction(**t) for t in transactions]
    
    async def update_status(
        self,
        transaction_id: str,
        status: str,
        processed_at: Optional[datetime] = None
    ) -> Optional[Transaction]:
        """
        Update transaction status.
        
        Args:
            transaction_id: Unique transaction identifier
            status: New status
            processed_at: Processing timestamp
            
        Returns:
            Updated transaction if found, None otherwise
        """
        update_data = {"status": status}
        if processed_at:
            update_data["processed_at"] = processed_at
        
        result = await self.collection.find_one_and_update(
            {"transaction_id": transaction_id},
            {"$set": update_data},
            return_document=True
        )
        
        return Transaction(**result) if result else None
    
    async def search(
        self,
        filters: Dict[str, Any],
        limit: int = 50,
        skip: int = 0
    ) -> List[Transaction]:
        """
        Search transactions with filters.
        
        Args:
            filters: MongoDB filter query
            limit: Maximum number of transactions to return
            skip: Number of transactions to skip
            
        Returns:
            List of matching transactions
        """
        cursor = self.collection.find(filters).sort("timestamp", -1).skip(skip).limit(limit)
        transactions = await cursor.to_list(length=limit)
        return [Transaction(**t) for t in transactions]
    
    async def count_by_status(self, status: str) -> int:
        """
        Count transactions by status.
        
        Args:
            status: Transaction status
            
        Returns:
            Count of transactions
        """
        return await self.collection.count_documents({"status": status})
    
    async def get_high_risk_transactions(
        self,
        threshold: float = 0.7,
        limit: int = 50
    ) -> List[Transaction]:
        """
        Get high-risk transactions above threshold.
        
        Args:
            threshold: Risk score threshold
            limit: Maximum number of transactions to return
            
        Returns:
            List of high-risk transactions
        """
        cursor = self.collection.find(
            {"risk_score": {"$gte": threshold}}
        ).sort("risk_score", -1).limit(limit)
        
        transactions = await cursor.to_list(length=limit)
        return [Transaction(**t) for t in transactions]
