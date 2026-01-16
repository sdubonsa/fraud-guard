"""
Decision API endpoints.
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.decision import DecisionCreate, DecisionResponse, Decision
from app.models.common import SuccessResponse, ErrorResponse
from app.services.decision_service import DecisionService
from app.db.mongodb import get_database


router = APIRouter(prefix="/decisions", tags=["Decisions"])


def get_decision_service(db: AsyncIOMotorDatabase = Depends(get_database)) -> DecisionService:
    """Dependency injection for decision service."""
    return DecisionService(db)


@router.post(
    "",
    response_model=SuccessResponse[DecisionResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create Decision",
    description="Create an analyst decision for a flagged transaction"
)
async def create_decision(
    decision_data: DecisionCreate,
    service: DecisionService = Depends(get_decision_service)
):
    """
    Create a new analyst decision.
    
    This will:
    1. Record the analyst's decision (approve/deny/escalate)
    2. Update the transaction status accordingly
    """
    try:
        decision = await service.create_decision(decision_data)
        
        response_data = DecisionResponse(
            transaction_id=decision.transaction_id,
            analyst_id=decision.analyst_id,
            decision=decision.decision,
            reason=decision.reason,
            timestamp=decision.timestamp
        )
        
        return SuccessResponse(
            message="Decision created successfully",
            data=response_data
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create decision: {str(e)}"
        )


@router.get(
    "/transaction/{transaction_id}",
    response_model=SuccessResponse[List[DecisionResponse]],
    status_code=status.HTTP_200_OK,
    summary="Get Decisions by Transaction",
    description="Retrieve all decisions for a specific transaction"
)
async def get_decisions_by_transaction(
    transaction_id: str,
    service: DecisionService = Depends(get_decision_service)
):
    """
    Get all decisions made for a specific transaction.
    """
    decisions = await service.get_decisions_by_transaction(transaction_id)
    
    response_data = [
        DecisionResponse(
            transaction_id=d.transaction_id,
            analyst_id=d.analyst_id,
            decision=d.decision,
            reason=d.reason,
            timestamp=d.timestamp
        )
        for d in decisions
    ]
    
    return SuccessResponse(
        message=f"Retrieved {len(response_data)} decisions for transaction {transaction_id}",
        data=response_data
    )


@router.get(
    "/analyst/{analyst_id}",
    response_model=SuccessResponse[List[DecisionResponse]],
    status_code=status.HTTP_200_OK,
    summary="Get Decisions by Analyst",
    description="Retrieve decisions made by a specific analyst"
)
async def get_decisions_by_analyst(
    analyst_id: str,
    limit: int = Query(50, ge=1, le=100, description="Maximum number of decisions"),
    service: DecisionService = Depends(get_decision_service)
):
    """
    Get all decisions made by a specific analyst.
    """
    decisions = await service.get_decisions_by_analyst(analyst_id, limit)
    
    response_data = [
        DecisionResponse(
            transaction_id=d.transaction_id,
            analyst_id=d.analyst_id,
            decision=d.decision,
            reason=d.reason,
            timestamp=d.timestamp
        )
        for d in decisions
    ]
    
    return SuccessResponse(
        message=f"Retrieved {len(response_data)} decisions by analyst {analyst_id}",
        data=response_data
    )


@router.get(
    "",
    response_model=SuccessResponse[List[DecisionResponse]],
    status_code=status.HTTP_200_OK,
    summary="Get Recent Decisions",
    description="Retrieve recent decisions across all analysts"
)
async def get_recent_decisions(
    limit: int = Query(100, ge=1, le=200, description="Maximum number of decisions"),
    service: DecisionService = Depends(get_decision_service)
):
    """
    Get recent decisions made by all analysts.
    """
    decisions = await service.get_recent_decisions(limit)
    
    response_data = [
        DecisionResponse(
            transaction_id=d.transaction_id,
            analyst_id=d.analyst_id,
            decision=d.decision,
            reason=d.reason,
            timestamp=d.timestamp
        )
        for d in decisions
    ]
    
    return SuccessResponse(
        message=f"Retrieved {len(response_data)} recent decisions",
        data=response_data
    )
