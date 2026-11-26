"""
FastAPI application entry point for ResolveAI.

Endpoints:
  POST   /api/disputes                       — create a new dispute
  GET    /api/disputes                       — list all disputes (paginated)
  GET    /api/disputes/{id}                  — get dispute details
  DELETE /api/disputes/{id}                  — soft-delete (ARCHIVED)
  POST   /api/disputes/{id}/analyze          — run agentic pipeline
  POST   /api/disputes/{id}/evidence         — upload evidence file
  GET    /api/disputes/{id}/audit-log        — audit log entries
  GET    /api/stats                          — aggregate dashboard stats
  GET    /api/policies                       — all policy codes
  GET    /health                             — liveness probe
"""

from __future__ import annotations

import os
import shutil
from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker, Session

from models import Base, Dispute, Evidence, Decision, AuditLog
from schemas import (
    DisputeCreate,
    DisputeUpdate,
    DisputeResponse,
    DisputeListResponse,
    DecisionResponse,
    EvidenceResponse,
    AuditLogResponse,
    DisputeStats,
    PolicyResponse,
    PoliciesListResponse,
    MessageResponse,
)
from agent_workflow import AgentWorkflow
from rag_service import RAGService
from ocr_service import OCRService

# ---------------------------------------------------------------------------
# Database setup
# ---------------------------------------------------------------------------

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./resolveai.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

# Auto-seed on first startup if database is empty
try:
    with SessionLocal() as _seed_db:
        if _seed_db.query(Dispute).count() == 0:
            from seed_data import run_seed as _run_seed
            _run_seed()
except Exception as _seed_err:
    print(f"Auto-seed skipped: {_seed_err}")

# ---------------------------------------------------------------------------
# Upload directory
# ---------------------------------------------------------------------------
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(
    title="ResolveAI Dispute Resolution API",
    description=(
        "Agentic chargeback and dispute resolution platform powered by "
        "a 4-stage AI pipeline and an 8-policy RAG knowledge base."
    ),
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _add_audit(db: Session, dispute_id: int, action: str,
               performed_by: str = "system", details: dict | None = None) -> None:
    log = AuditLog(
        dispute_id=dispute_id,
        action=action,
        performed_by=performed_by,
        details=details or {},
    )
    db.add(log)
    db.commit()


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------

@app.get("/health", tags=["System"])
def health():
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat(), "version": "2.0.0"}


# ---------------------------------------------------------------------------
# Stats
# ---------------------------------------------------------------------------

@app.get("/api/stats", response_model=DisputeStats, tags=["Dashboard"])
def get_stats(db: Session = Depends(get_db)):
    total = db.query(func.count(Dispute.id)).scalar() or 0
    resolved = db.query(func.count(Dispute.id)).filter(Dispute.status == "RESOLVED").scalar() or 0
    pending = db.query(func.count(Dispute.id)).filter(Dispute.status == "PENDING").scalar() or 0
    in_review = db.query(func.count(Dispute.id)).filter(Dispute.status == "IN_REVIEW").scalar() or 0
    archived = db.query(func.count(Dispute.id)).filter(Dispute.status == "ARCHIVED").scalar() or 0
    total_amount = db.query(func.sum(Dispute.amount)).scalar() or 0.0
    avg_conf_raw = db.query(func.avg(Dispute.confidence_score)).scalar()
    avg_conf = round(float(avg_conf_raw), 4) if avg_conf_raw is not None else 0.0

    # Win rates from decisions
    approved = db.query(func.count(Decision.id)).filter(Decision.outcome == "APPROVED").scalar() or 0
    denied = db.query(func.count(Decision.id)).filter(Decision.outcome == "DENIED").scalar() or 0
    total_decisions = db.query(func.count(Decision.id)).scalar() or 1  # avoid div/0

    return DisputeStats(
        total_disputes=total,
        resolved_count=resolved,
        pending_count=pending,
        in_review_count=in_review,
        archived_count=archived,
        avg_confidence_score=avg_conf,
        total_amount_disputed=round(float(total_amount), 2),
        win_rate_customer=round(approved / total_decisions, 4),
        win_rate_merchant=round(denied / total_decisions, 4),
    )


# ---------------------------------------------------------------------------
# Policies
# ---------------------------------------------------------------------------

@app.get("/api/policies", response_model=PoliciesListResponse, tags=["Policies"])
def get_policies():
    policies = RAGService.get_all_policies()
    return PoliciesListResponse(total=len(policies), policies=policies)


# ---------------------------------------------------------------------------
# Disputes — CRUD
# ---------------------------------------------------------------------------

@app.post("/api/disputes", response_model=DisputeResponse, status_code=201, tags=["Disputes"])
def create_dispute(payload: DisputeCreate, db: Session = Depends(get_db)):
    existing = db.query(Dispute).filter(Dispute.transaction_id == payload.transaction_id).first()
    if existing:
        raise HTTPException(status_code=409, detail=f"Dispute with transaction_id '{payload.transaction_id}' already exists.")

    dispute = Dispute(**payload.model_dump())
    db.add(dispute)
    db.commit()
    db.refresh(dispute)

    _add_audit(db, dispute.id, "DISPUTE_CREATED", details={"transaction_id": dispute.transaction_id, "amount": dispute.amount})
    return dispute


@app.get("/api/disputes", response_model=DisputeListResponse, tags=["Disputes"])
def list_disputes(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(Dispute)
    if status:
        q = q.filter(Dispute.status == status.upper())
    if priority:
        q = q.filter(Dispute.priority == priority.upper())
    total = q.count()
    items = q.order_by(Dispute.created_at.desc()).offset(skip).limit(limit).all()
    return DisputeListResponse(total=total, items=items)


@app.get("/api/disputes/{dispute_id}", response_model=DisputeResponse, tags=["Disputes"])
def get_dispute(dispute_id: int, db: Session = Depends(get_db)):
    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise HTTPException(status_code=404, detail="Dispute not found.")
    return dispute


@app.patch("/api/disputes/{dispute_id}", response_model=DisputeResponse, tags=["Disputes"])
def update_dispute(dispute_id: int, payload: DisputeUpdate, db: Session = Depends(get_db)):
    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise HTTPException(status_code=404, detail="Dispute not found.")
    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(dispute, key, value)
    dispute.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(dispute)
    _add_audit(db, dispute.id, "DISPUTE_UPDATED", details=update_data)
    return dispute


@app.delete("/api/disputes/{dispute_id}", response_model=MessageResponse, tags=["Disputes"])
def delete_dispute(dispute_id: int, db: Session = Depends(get_db)):
    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise HTTPException(status_code=404, detail="Dispute not found.")
    if dispute.status == "ARCHIVED":
        raise HTTPException(status_code=409, detail="Dispute is already archived.")
    dispute.status = "ARCHIVED"
    dispute.updated_at = datetime.utcnow()
    db.commit()
    _add_audit(db, dispute.id, "DISPUTE_ARCHIVED")
    return MessageResponse(message="Dispute archived successfully.", detail=f"Dispute #{dispute_id} status set to ARCHIVED.")


# ---------------------------------------------------------------------------
# Evidence upload
# ---------------------------------------------------------------------------

@app.post("/api/disputes/{dispute_id}/evidence", response_model=EvidenceResponse, tags=["Evidence"])
async def upload_evidence(
    dispute_id: int,
    request: Request,
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise HTTPException(status_code=404, detail="Dispute not found.")

    dispute_dir = os.path.join(UPLOAD_DIR, str(dispute_id))
    os.makedirs(dispute_dir, exist_ok=True)

    content_type = request.headers.get("content-type", "")
    if file is not None:
        file_name = file.filename or f"evidence_{datetime.utcnow().timestamp()}.txt"
        file_type = file.content_type or "application/octet-stream"
        file_path = os.path.join(dispute_dir, file_name)
        with open(file_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
        raw_text = OCRService.extract_text_from_file(file_path)
    elif "application/json" in content_type:
        body = await request.json()
        file_name = body.get("file_name") or f"evidence_{int(datetime.utcnow().timestamp())}.txt"
        file_type = body.get("evidence_type") or "text/plain"
        raw_text = body.get("raw_text") or ""
        file_path = os.path.join(dispute_dir, file_name)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(raw_text)
    else:
        raise HTTPException(status_code=400, detail="Provide a multipart file or JSON payload with raw_text.")

    metadata = OCRService.parse_document(raw_text)

    evidence = Evidence(
        dispute_id=dispute_id,
        file_name=file_name,
        file_type=file_type,
        file_path=file_path,
        parsed_text=raw_text[:5000] if raw_text else None,
        parsed_metadata=metadata,
    )
    db.add(evidence)
    db.commit()
    db.refresh(evidence)

    _add_audit(db, dispute_id, "EVIDENCE_UPLOADED", details={"file_name": file_name, "confidence": metadata.get("confidence_score")})
    return evidence


@app.get("/api/disputes/{dispute_id}/evidence", response_model=List[EvidenceResponse], tags=["Evidence"])
def list_evidence(dispute_id: int, db: Session = Depends(get_db)):
    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise HTTPException(status_code=404, detail="Dispute not found.")
    return dispute.evidence


@app.get("/api/disputes/{dispute_id}/decision", response_model=DecisionResponse, tags=["Analysis"])
def get_decision(dispute_id: int, db: Session = Depends(get_db)):
    decision = db.query(Decision).filter(Decision.dispute_id == dispute_id).first()
    if not decision:
        raise HTTPException(status_code=404, detail="Decision not found for this dispute.")
    return decision


# ---------------------------------------------------------------------------
# Analyze — run agentic pipeline
# ---------------------------------------------------------------------------

@app.post("/api/disputes/{dispute_id}/analyze", response_model=DecisionResponse, tags=["Analysis"])
@app.post("/api/disputes/{dispute_id}/evaluate", response_model=DecisionResponse, tags=["Analysis"])
@app.post("/api/disputes/{dispute_id}/resolve", response_model=DecisionResponse, tags=["Analysis"])
def analyze_dispute(dispute_id: int, db: Session = Depends(get_db)):
    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise HTTPException(status_code=404, detail="Dispute not found.")

    if dispute.status == "ARCHIVED":
        raise HTTPException(status_code=409, detail="Cannot analyze an archived dispute.")

    # Collect evidence texts
    evidence_texts: list[str] = []
    for ev in dispute.evidence:
        if ev.parsed_text:
            evidence_texts.append(ev.parsed_text)

    # Run pipeline
    dispute.status = "IN_REVIEW"
    dispute.updated_at = datetime.utcnow()
    db.commit()

    _add_audit(db, dispute_id, "ANALYSIS_STARTED")

    result = AgentWorkflow.run(
        dispute_id=dispute_id,
        reason=dispute.reason,
        amount=dispute.amount,
        evidence_texts=evidence_texts,
        merchant_name=dispute.merchant_name,
    )

    # Persist / update decision
    existing_decision = db.query(Decision).filter(Decision.dispute_id == dispute_id).first()
    if existing_decision:
        existing_decision.outcome = result["outcome"]
        existing_decision.reasoning = result["final_reasoning"]
        existing_decision.policy_references = result["policy_references"]
        existing_decision.recommended_action = result["recommended_action"]
        existing_decision.risk_flags = result["risk_flags"]
        existing_decision.processing_time_seconds = result["processing_time_seconds"]
        existing_decision.evidence_summary = result["evidence_summary"]
        existing_decision.confidence_score = result["confidence_score"]
        db.commit()
        db.refresh(existing_decision)
        decision = existing_decision
    else:
        decision = Decision(
            dispute_id=dispute_id,
            outcome=result["outcome"],
            reasoning=result["final_reasoning"],
            policy_references=result["policy_references"],
            recommended_action=result["recommended_action"],
            risk_flags=result["risk_flags"],
            processing_time_seconds=result["processing_time_seconds"],
            evidence_summary=result["evidence_summary"],
            confidence_score=result["confidence_score"],
        )
        db.add(decision)
        db.commit()
        db.refresh(decision)

    # Update dispute status and confidence
    dispute.status = "RESOLVED" if result["outcome"] in ("APPROVED", "DENIED") else "IN_REVIEW"
    dispute.confidence_score = result["confidence_score"]
    dispute.updated_at = datetime.utcnow()
    db.commit()

    _add_audit(db, dispute_id, "ANALYSIS_COMPLETED", details={
        "outcome": result["outcome"],
        "recommended_action": result["recommended_action"],
        "confidence_score": result["confidence_score"],
        "risk_flags": result["risk_flags"],
        "processing_time_ms": result["processing_time_ms"],
    })

    return decision


# ---------------------------------------------------------------------------
# Audit log
# ---------------------------------------------------------------------------

@app.get("/api/disputes/{dispute_id}/audit-log", response_model=List[AuditLogResponse], tags=["Audit"])
def get_audit_log(dispute_id: int, db: Session = Depends(get_db)):
    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise HTTPException(status_code=404, detail="Dispute not found.")
    logs = (
        db.query(AuditLog)
        .filter(AuditLog.dispute_id == dispute_id)
        .order_by(AuditLog.timestamp.asc())
        .all()
    )
    return logs
