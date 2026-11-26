"""
SQLAlchemy ORM models for ResolveAI.
"""

from sqlalchemy import (
    Column, Integer, String, Float, Text, DateTime, ForeignKey, JSON, Boolean
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Dispute(Base):
    __tablename__ = "disputes"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String, unique=True, index=True, nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    reason = Column(String, nullable=False)          # e.g. "Item Not Received"
    status = Column(String, default="PENDING")        # PENDING | IN_REVIEW | RESOLVED | ARCHIVED
    priority = Column(String, default="NORMAL")       # LOW | NORMAL | HIGH | CRITICAL
    card_type = Column(String, nullable=True)          # VISA | MASTERCARD | AMEX | DISCOVER
    merchant_name = Column(String, nullable=True)
    merchant_category = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    confidence_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    evidence = relationship("Evidence", back_populates="dispute", cascade="all, delete-orphan")
    decision = relationship("Decision", back_populates="dispute", uselist=False, cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="dispute", cascade="all, delete-orphan")


class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(Integer, primary_key=True, index=True)
    dispute_id = Column(Integer, ForeignKey("disputes.id"), nullable=False)
    file_name = Column(String, nullable=False)
    file_type = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    parsed_text = Column(Text, nullable=True)
    parsed_metadata = Column(JSON, nullable=True)   # rich entity extraction result
    uploaded_at = Column(DateTime, default=datetime.utcnow)

    dispute = relationship("Dispute", back_populates="evidence")


class Decision(Base):
    __tablename__ = "decisions"

    id = Column(Integer, primary_key=True, index=True)
    dispute_id = Column(Integer, ForeignKey("disputes.id"), nullable=False, unique=True)
    outcome = Column(String, nullable=False)          # APPROVED | DENIED | PARTIAL | PENDING_INFO
    reasoning = Column(Text, nullable=True)
    policy_references = Column(JSON, nullable=True)   # list of policy codes cited
    recommended_action = Column(String, nullable=True)  # APPROVE_REFUND | DENY_CLAIM | REQUEST_MORE_EVIDENCE
    risk_flags = Column(JSON, nullable=True)           # list of risk flag strings
    processing_time_seconds = Column(Float, nullable=True)
    evidence_summary = Column(JSON, nullable=True)     # counts, key entities found
    confidence_score = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    dispute = relationship("Dispute", back_populates="decision")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    dispute_id = Column(Integer, ForeignKey("disputes.id"), nullable=False)
    action = Column(String, nullable=False)           # e.g. "DISPUTE_CREATED", "EVIDENCE_UPLOADED"
    performed_by = Column(String, nullable=False, default="system")
    timestamp = Column(DateTime, default=datetime.utcnow)
    details = Column(JSON, nullable=True)             # any extra context

    dispute = relationship("Dispute", back_populates="audit_logs")
