"""
Pydantic schemas for payment endpoints
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from decimal import Decimal
from datetime import datetime


# Request schemas
class BeneficiaryInput(BaseModel):
    """Beneficiary information in payment request"""
    id: Optional[str] = None
    name: str
    acct_ref: Optional[str] = None


class DeviceInput(BaseModel):
    """Device information"""
    fingerprint: str
    seen_before: Optional[bool] = None


class PaymentQuoteRequest(BaseModel):
    """Request to quote a payment"""
    user_id: str
    beneficiary: BeneficiaryInput
    amount: Decimal = Field(gt=0, description="Payment amount, must be positive")
    currency: str = Field(default="SGD", min_length=3, max_length=3)
    memo: Optional[str] = None
    device: Optional[DeviceInput] = None


class PaymentExecuteRequest(BaseModel):
    """Request to execute a quoted payment"""
    quote_id: str


class ClientEventRequest(BaseModel):
    """Client telemetry event"""
    event: str
    payment_id: Optional[str] = None
    meta: Optional[dict] = None


# Response schemas
class RiskMessage(BaseModel):
    """Warning message for user"""
    title: str
    body: str
    chips: List[str]


class InterventionResponse(BaseModel):
    """Intervention details"""
    message: RiskMessage
    ctas: List[str]
    policy_version: str


class RiskPayload(BaseModel):
    """Risk assessment result"""
    tier: str
    score: float
    canonical_reasons: List[str]
    cop_result: str
    explanation: str
    intervention: Optional[InterventionResponse] = None
    latency_ms: float
    vendor_sources: Optional[List[dict]] = None
    features: Optional[dict] = None
    policy_version: Optional[str] = None


class PaymentQuoteResponse(BaseModel):
    """Response to quote request"""
    quote_id: str
    fees: Decimal = Decimal("0.00")
    risk: Optional[RiskPayload] = None


class PaymentExecuteResponse(BaseModel):
    """Response to execute request"""
    payment_id: str
    status: str
    executed_at: datetime


class ClientEventResponse(BaseModel):
    """Response to client event"""
    success: bool
    event_id: str
