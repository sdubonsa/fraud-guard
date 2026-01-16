"""
Transaction service - Business logic layer for transactions.
"""
from typing import List, Optional
from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.transaction import Transaction, TransactionCreate, TransactionResponse
from app.models.common import TransactionStatus, RiskLevel
from app.db.repositories.transaction_repository import TransactionRepository


class TransactionService:
    """Service layer for transaction operations."""
    
    def __init__(self, db: AsyncIOMotorDatabase):
        self.repository = TransactionRepository(db)
    
    async def create_transaction(self, transaction_data: TransactionCreate) -> Transaction:
        """
        Create a new transaction with basic risk assessment.
        
        Args:
            transaction_data: Transaction data to create
            
        Returns:
            Created transaction with risk score
        """
        # Create transaction with initial risk assessment
        # For now, using a simple rule-based approach
        # Will be replaced with ML model later
        risk_score = self._calculate_risk_score(transaction_data)
        risk_level = self._determine_risk_level(risk_score)
        
        # Convert to Transaction model
        transaction_dict = transaction_data.model_dump()
        transaction_dict["risk_score"] = risk_score
        transaction_dict["risk_level"] = risk_level
        
        # Determine initial status
        if risk_score >= 0.7:
            transaction_dict["status"] = TransactionStatus.FLAGGED
            transaction_dict["flagged_at"] = datetime.utcnow()
        else:
            transaction_dict["status"] = TransactionStatus.PROCESSED
            transaction_dict["processed_at"] = datetime.utcnow()
        
        transaction = Transaction(**transaction_dict)
        
        # Save to database
        created_transaction = await self.repository.create(transaction)
        return created_transaction
    
    async def get_transaction(self, transaction_id: str) -> Optional[Transaction]:
        """
        Get transaction by ID.
        
        Args:
            transaction_id: Transaction identifier
            
        Returns:
            Transaction if found, None otherwise
        """
        return await self.repository.get_by_id(transaction_id)
    
    async def get_flagged_transactions(
        self,
        limit: int = 50,
        skip: int = 0
    ) -> List[Transaction]:
        """
        Get all flagged transactions for review.
        
        Args:
            limit: Maximum number of transactions
            skip: Number to skip for pagination
            
        Returns:
            List of flagged transactions
        """
        return await self.repository.get_flagged_transactions(limit, skip)
    
    async def get_user_transactions(
        self,
        user_id: str,
        limit: int = 20
    ) -> List[Transaction]:
        """
        Get transactions by user ID.
        
        Args:
            user_id: User identifier
            limit: Maximum number of transactions
            
        Returns:
            List of user transactions
        """
        return await self.repository.get_by_user(user_id, limit)
    
    async def update_transaction_status(
        self,
        transaction_id: str,
        status: str
    ) -> Optional[Transaction]:
        """
        Update transaction status.
        
        Args:
            transaction_id: Transaction identifier
            status: New status
            
        Returns:
            Updated transaction
        """
        processed_at = datetime.utcnow() if status == TransactionStatus.PROCESSED else None
        return await self.repository.update_status(transaction_id, status, processed_at)
    
    def _calculate_risk_score(self, transaction: TransactionCreate) -> float:
        """
        Calculate risk score using simple rules.
        TODO: Replace with ML model.
        
        Args:
            transaction: Transaction data
            
        Returns:
            Risk score between 0 and 1
        """
        risk_score = 0.0
        
        # Rule 1: High amount transactions are riskier
        if transaction.amount > 1000:
            risk_score += 0.3
        if transaction.amount > 5000:
            risk_score += 0.2
        if transaction.amount > 10000:
            risk_score += 0.2
        
        # Rule 2: International transactions may be riskier
        if transaction.location and transaction.location.country:
            if transaction.location.country not in ["US", "CA", "GB", "AU"]:
                risk_score += 0.2
        
        # Rule 3: Unknown device increases risk
        if not transaction.device_info or not transaction.device_info.device_id:
            risk_score += 0.15
        
        # Cap at 1.0
        return min(risk_score, 1.0)
    
    def _determine_risk_level(self, risk_score: float) -> str:
        """
        Determine risk level from score.
        
        Args:
            risk_score: Risk score between 0 and 1
            
        Returns:
            Risk level classification
        """
        if risk_score >= 0.8:
            return RiskLevel.CRITICAL
        elif risk_score >= 0.6:
            return RiskLevel.HIGH
        elif risk_score >= 0.3:
            return RiskLevel.MEDIUM
        else:
            return RiskLevel.LOW
