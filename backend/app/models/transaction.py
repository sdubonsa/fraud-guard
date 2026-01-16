"""
Transaction data models.
"""
from datetime import datetime
from typing import Optional, Dict, Any
from pydantic import BaseModel, Field
from bson import ObjectId

from app.models.common import TransactionStatus, RiskLevel


class PyObjectId(ObjectId):
    """Custom ObjectId type for Pydantic."""
    
    @classmethod
    def __get_validators__(cls):
        yield cls.validate
    
    @classmethod
    def validate(cls, v):
        if not ObjectId.is_valid(v):
            raise ValueError("Invalid ObjectId")
        return ObjectId(v)
    
    @classmethod
    def __get_pydantic_json_schema__(cls, field_schema):
        field_schema.update(type="string")


class TransactionLocation(BaseModel):
    """Transaction location information."""
    ip_address: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class DeviceInfo(BaseModel):
    """Device information."""
    device_id: Optional[str] = None
    device_type: Optional[str] = None  # mobile, desktop, tablet
    os: Optional[str] = None
    browser: Optional[str] = None
    user_agent: Optional[str] = None


class TransactionBase(BaseModel):
    """Base transaction schema."""
    transaction_id: str = Field(..., description="Unique transaction identifier")
    user_id: str = Field(..., description="User identifier")
    merchant_id: str = Field(..., description="Merchant identifier")
    amount: float = Field(..., gt=0, description="Transaction amount")
    currency: str = Field(default="USD", description="Currency code")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    location: Optional[TransactionLocation] = None
    device_info: Optional[DeviceInfo] = None
    payment_method: Optional[str] = None  # credit_card, debit_card, bank_transfer, etc.
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class TransactionCreate(TransactionBase):
    """Schema for creating a new transaction."""
    pass


class Transaction(TransactionBase):
    """Complete transaction schema with risk assessment."""
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    risk_score: float = Field(default=0.0, ge=0.0, le=1.0, description="Risk score from 0 to 1")
    risk_level: str = Field(default=RiskLevel.LOW, description="Risk level classification")
    status: str = Field(default=TransactionStatus.PENDING, description="Transaction status")
    flagged_at: Optional[datetime] = None
    processed_at: Optional[datetime] = None
    features: Optional[Dict[str, Any]] = Field(default_factory=dict, description="Extracted features for ML")
    model_version: Optional[str] = None
    
    class Config:
        populate_by_name = True
        arbitrary_types_allowed = True
        json_encoders = {ObjectId: str}
        json_schema_extra = {
            "example": {
                "transaction_id": "TXN-123456",
                "user_id": "USER-001",
                "merchant_id": "MERCH-789",
                "amount": 299.99,
                "currency": "USD",
                "timestamp": "2026-01-12T10:30:00Z",
                "risk_score": 0.85,
                "risk_level": "high",
                "status": "flagged"
            }
        }


class TransactionResponse(BaseModel):
    """Transaction response schema for API."""
    transaction_id: str
    user_id: str
    merchant_id: str
    amount: float
    currency: str
    timestamp: datetime
    risk_score: float
    risk_level: str
    status: str
    flagged_at: Optional[datetime] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "transaction_id": "TXN-123456",
                "user_id": "USER-001",
                "merchant_id": "MERCH-789",
                "amount": 299.99,
                "currency": "USD",
                "timestamp": "2026-01-12T10:30:00Z",
                "risk_score": 0.85,
                "risk_level": "high",
                "status": "flagged",
                "flagged_at": "2026-01-12T10:30:01Z"
            }
        }


class TransactionUpdate(BaseModel):
    """Schema for updating transaction status."""
    status: Optional[str] = None
    processed_at: Optional[datetime] = None
