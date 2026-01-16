"""
Transaction API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.transaction import (
    TransactionCreate,
    TransactionResponse,
    Transaction
)
from app.models.common import SuccessResponse, ErrorResponse
from app.services.transaction_service import TransactionService
from app.db.mongodb import get_database


router = APIRouter(prefix="/transactions", tags=["Transactions"])


def get_transaction_service(db: AsyncIOMotorDatabase = Depends(get_database)) -> TransactionService:
    """Dependency injection for transaction service."""
    return TransactionService(db)


@router.post(
    "",
    response_model=SuccessResponse[TransactionResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create Transaction",
    description="Create a new transaction and perform risk assessment"
)
async def create_transaction(
    transaction_data: TransactionCreate,
    service: TransactionService = Depends(get_transaction_service)
):
    """
    Create a new transaction.
    
    The transaction will be automatically assessed for fraud risk.
    If risk score >= 0.7, it will be flagged for analyst review.
    """
    try:
        transaction = await service.create_transaction(transaction_data)
        
        response_data = TransactionResponse(
            transaction_id=transaction.transaction_id,
            user_id=transaction.user_id,
            merchant_id=transaction.merchant_id,
            amount=transaction.amount,
            currency=transaction.currency,
            timestamp=transaction.timestamp,
            risk_score=transaction.risk_score,
            risk_level=transaction.risk_level,
            status=transaction.status,
            flagged_at=transaction.flagged_at
        )
        
        return SuccessResponse(
            message="Transaction created successfully",
            data=response_data
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create transaction: {str(e)}"
        )


@router.get(
    "/{transaction_id}",
    response_model=SuccessResponse[TransactionResponse],
    status_code=status.HTTP_200_OK,
    summary="Get Transaction",
    description="Retrieve a transaction by ID"
)
async def get_transaction(
    transaction_id: str,
    service: TransactionService = Depends(get_transaction_service)
):
    """
    Get a transaction by its unique ID.
    """
    transaction = await service.get_transaction(transaction_id)
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transaction {transaction_id} not found"
        )
    
    response_data = TransactionResponse(
        transaction_id=transaction.transaction_id,
        user_id=transaction.user_id,
        merchant_id=transaction.merchant_id,
        amount=transaction.amount,
        currency=transaction.currency,
        timestamp=transaction.timestamp,
        risk_score=transaction.risk_score,
        risk_level=transaction.risk_level,
        status=transaction.status,
        flagged_at=transaction.flagged_at
    )
    
    return SuccessResponse(
        message="Transaction retrieved successfully",
        data=response_data
    )


@router.get(
    "",
    response_model=SuccessResponse[List[TransactionResponse]],
    status_code=status.HTTP_200_OK,
    summary="Get Flagged Transactions",
    description="Retrieve flagged transactions for analyst review"
)
async def get_flagged_transactions(
    limit: int = Query(50, ge=1, le=100, description="Maximum number of transactions"),
    skip: int = Query(0, ge=0, description="Number of transactions to skip"),
    service: TransactionService = Depends(get_transaction_service)
):
    """
    Get all flagged transactions that require analyst review.
    """
    transactions = await service.get_flagged_transactions(limit, skip)
    
    response_data = [
        TransactionResponse(
            transaction_id=t.transaction_id,
            user_id=t.user_id,
            merchant_id=t.merchant_id,
            amount=t.amount,
            currency=t.currency,
            timestamp=t.timestamp,
            risk_score=t.risk_score,
            risk_level=t.risk_level,
            status=t.status,
            flagged_at=t.flagged_at
        )
        for t in transactions
    ]
    
    return SuccessResponse(
        message=f"Retrieved {len(response_data)} flagged transactions",
        data=response_data
    )


@router.get(
    "/user/{user_id}",
    response_model=SuccessResponse[List[TransactionResponse]],
    status_code=status.HTTP_200_OK,
    summary="Get User Transactions",
    description="Retrieve transactions for a specific user"
)
async def get_user_transactions(
    user_id: str,
    limit: int = Query(20, ge=1, le=100, description="Maximum number of transactions"),
    service: TransactionService = Depends(get_transaction_service)
):
    """
    Get all transactions for a specific user.
    """
    transactions = await service.get_user_transactions(user_id, limit)
    
    response_data = [
        TransactionResponse(
            transaction_id=t.transaction_id,
            user_id=t.user_id,
            merchant_id=t.merchant_id,
            amount=t.amount,
            currency=t.currency,
            timestamp=t.timestamp,
            risk_score=t.risk_score,
            risk_level=t.risk_level,
            status=t.status,
            flagged_at=t.flagged_at
        )
        for t in transactions
    ]
    
    return SuccessResponse(
        message=f"Retrieved {len(response_data)} transactions for user {user_id}",
        data=response_data
    )
