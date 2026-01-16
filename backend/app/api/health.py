"""
Health check API endpoints.
"""
from fastapi import APIRouter, status
from datetime import datetime
from typing import Dict, Any

from app.models.common import SuccessResponse
from app.db.mongodb import check_mongodb_connection


router = APIRouter(prefix="/health", tags=["Health"])


@router.get(
    "",
    response_model=SuccessResponse[Dict[str, Any]],
    status_code=status.HTTP_200_OK,
    summary="Health Check",
    description="Check the health status of the API service"
)
async def health_check():
    """
    Basic health check endpoint.
    
    Returns:
        SuccessResponse with service health information
    """
    # Check MongoDB connection
    db_healthy = await check_mongodb_connection()
    
    health_data = {
        "status": "healthy" if db_healthy else "degraded",
        "service": "FraudGuard API",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0",
        "database": "connected" if db_healthy else "disconnected"
    }
    
    return SuccessResponse(
        message="Service is healthy" if db_healthy else "Service is degraded",
        data=health_data
    )


@router.get(
    "/ping",
    response_model=SuccessResponse[Dict[str, str]],
    status_code=status.HTTP_200_OK,
    summary="Simple Ping",
    description="Simple ping endpoint for quick checks"
)
async def ping():
    """
    Simple ping endpoint.
    
    Returns:
        SuccessResponse with pong message
    """
    return SuccessResponse(
        message="Service is running",
        data={"ping": "pong"}
    )
