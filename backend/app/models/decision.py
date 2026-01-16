"""
Decision data models for analyst actions.
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from bson import ObjectId

from app.models.common import DecisionType
from app.models.transaction import PyObjectId


class DecisionBase(BaseModel):
    """Base decision schema."""
    transaction_id: str = Field(..., description="Associated transaction ID")
    analyst_id: str = Field(..., description="Analyst who made the decision")
    decision: str = Field(..., description="Decision type: approve, deny, or escalate")
    reason: Optional[str] = Field(None, description="Reason for the decision")
    notes: Optional[str] = Field(None, description="Additional notes")


class DecisionCreate(DecisionBase):
    """Schema for creating a new decision."""
    pass


class Decision(DecisionBase):
    """Complete decision schema."""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        json_schema_extra = {
            "example": {
                "transaction_id": "TXN-123456",
                "analyst_id": "ANALYST-001",
                "decision": "deny",
                "reason": "Suspicious transaction pattern detected",
                "notes": "Multiple high-value transactions in short timeframe",
                "timestamp": "2026-01-12T10:35:00Z"
            }
        }


class DecisionResponse(BaseModel):
    """Decision response schema for API."""
    transaction_id: str
    analyst_id: str
    decision: str
    reason: Optional[str] = None
    timestamp: datetime
    
    class Config:
        json_schema_extra = {
            "example": {
                "transaction_id": "TXN-123456",
                "analyst_id": "ANALYST-001",
                "decision": "deny",
                "reason": "Suspicious transaction pattern detected",
                "timestamp": "2026-01-12T10:35:00Z"
            }
        }
