"""
Pydantic schemas for ResolveAI request/response models.
"""

from pydantic import BaseModel, Field, model_validator
from typing import Optional, List, Any, Dict
from datetime import datetime


# ---------------------------------------------------------------------------
# Evidence schemas
# ---------------------------------------------------------------------------

class EvidenceBase(BaseModel):
    file_name: str
    file_type: str


class EvidenceCreate(EvidenceBase):
    file_path: str


class EvidenceResponse(EvidenceBase):
    id: int
    dispute_id: int
    file_path: str
    parsed_text: Optional[str] = None
    parsed_metadata: Optional[Dict[str, Any]] = None
    uploaded_at: datetime

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Decision schemas
# ---------------------------------------------------------------------------

class DecisionBase(BaseModel):
    outcome: str
    reasoning: Optional[str] = None
    policy_references: Optional[List[str]] = None
    recommended_action: Optional[str] = None
    risk_flags: Optional[List[str]] = None
    processing_time_seconds: Optional[float] = None
    evidence_summary: Optional[Dict[str, Any]] = None
    confidence_score: Optional[float] = None


class DecisionCreate(DecisionBase):
    dispute_id: int


class DecisionResponse(DecisionBase):
    id: int
    dispute_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# AuditLog schemas
# ---------------------------------------------------------------------------

class AuditLogResponse(BaseModel):
    id: int
    dispute_id: int
    action: str
    performed_by: str
    timestamp: datetime
    details: Optional[Dict[str, Any]] = None

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Dispute schemas
# ---------------------------------------------------------------------------

class DisputeBase(BaseModel):
    transaction_id: str
    amount: float
    currency: str = "USD"
    reason: str
    priority: str = "NORMAL"
    card_type: Optional[str] = None
    merchant_name: Optional[str] = None
    merchant_category: Optional[str] = None
    description: Optional[str] = None


class DisputeCreate(DisputeBase):
    model_config = {"extra": "ignore"}

    @model_validator(mode="before")
    @classmethod
    def normalize_reason_alias(cls, data: Any) -> Any:
        if isinstance(data, dict) and "reason" not in data and "dispute_reason" in data:
            data = {**data, "reason": data["dispute_reason"]}
        return data


class DisputeUpdate(BaseModel):
    status: Optional[str] = None
    priority: Optional[str] = None
    card_type: Optional[str] = None
    merchant_name: Optional[str] = None
    merchant_category: Optional[str] = None
    description: Optional[str] = None


class DisputeResponse(DisputeBase):
    id: int
    status: str
    confidence_score: Optional[float] = None
    created_at: datetime
    updated_at: datetime
    evidence: List[EvidenceResponse] = []
    decision: Optional[DecisionResponse] = None

    model_config = {"from_attributes": True}


class DisputeListResponse(BaseModel):
    total: int
    items: List[DisputeResponse]


# ---------------------------------------------------------------------------
# Stats / Dashboard schema
# ---------------------------------------------------------------------------

class DisputeStats(BaseModel):
    total_disputes: int
    resolved_count: int
    pending_count: int
    in_review_count: int
    archived_count: int
    avg_confidence_score: float
    total_amount_disputed: float
    win_rate_customer: float   # fraction of APPROVED outcomes
    win_rate_merchant: float   # fraction of DENIED outcomes


# ---------------------------------------------------------------------------
# Policy schema
# ---------------------------------------------------------------------------

class PolicyResponse(BaseModel):
    code: str
    name: str
    description: str
    typical_resolution_days: int
    success_rate: float
    applicable_conditions: List[str]
    merchant_burden: str
    customer_burden: str


class PoliciesListResponse(BaseModel):
    total: int
    policies: List[PolicyResponse]


# ---------------------------------------------------------------------------
# Generic message
# ---------------------------------------------------------------------------

class MessageResponse(BaseModel):
    message: str
    detail: Optional[str] = None
