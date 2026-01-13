"""
Common models for API responses and shared data structures.
"""
from typing import Generic, TypeVar, Optional, Any
from pydantic import BaseModel, Field


# Generic type for data payload
T = TypeVar('T')


class SuccessResponse(BaseModel, Generic[T]):
    """
    Standardized success response model.
    
    Example:
        {
            "message": "Transaction retrieved successfully",
            "data": {...}
        }
    """
    message: str = Field(..., description="Success message describing the operation")
    data: Optional[T] = Field(None, description="Response payload data")

    class Config:
        json_schema_extra = {
            "example": {
                "message": "Operation completed successfully",
                "data": {"id": "123", "status": "active"}
            }
        }


class ErrorResponse(BaseModel):
    """
    Standardized error response model.
    
    Example:
        {
            "error": "ValidationError",
            "message": "Invalid transaction ID format"
        }
    """
    error: str = Field(..., description="Error type or code")
    message: str = Field(..., description="Detailed error message")

    class Config:
        json_schema_extra = {
            "example": {
                "error": "NotFoundError",
                "message": "Transaction not found"
            }
        }


# Common enums and constants
class TransactionStatus(str):
    """Transaction processing status"""
    PENDING = "pending"
    FLAGGED = "flagged"
    APPROVED = "approved"
    DENIED = "denied"
    PROCESSED = "processed"


class DecisionType(str):
    """Analyst decision types"""
    APPROVE = "approve"
    DENY = "deny"
    ESCALATE = "escalate"


class RiskLevel(str):
    """Risk level classification"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
