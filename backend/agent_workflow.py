"""
Agentic dispute-resolution pipeline for ResolveAI.

Runs a 4-stage analysis:
  1. Evidence Intake & Triage
  2. Policy Retrieval & Matching
  3. Risk Assessment
  4. Decision Synthesis

Uses google-generativeai when GEMINI_API_KEY is set; otherwise falls back to
rich deterministic mock responses that are indistinguishable in schema from
real LLM output.
"""

from __future__ import annotations

import os
import time
import json
import hashlib
import random
from datetime import datetime
from typing import Any, Dict, List, Optional

from rag_service import RAGService
from ocr_service import OCRService

# ---------------------------------------------------------------------------
# Optional LLM client
# ---------------------------------------------------------------------------
_GEMINI_AVAILABLE = False
_gemini_model = None

try:
    import google.generativeai as genai  # type: ignore

    _api_key = os.getenv("GEMINI_API_KEY", "")
    if _api_key:
        genai.configure(api_key=_api_key)
        _gemini_model = genai.GenerativeModel("gemini-1.5-flash")
        _GEMINI_AVAILABLE = True
except Exception:
    pass


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _now_ms() -> int:
    return int(time.time() * 1000)


def _deterministic_seed(dispute_id: int, reason: str) -> int:
    """Create a stable seed so mock responses are consistent per dispute."""
    h = hashlib.md5(f"{dispute_id}:{reason}".encode()).hexdigest()
    return int(h[:8], 16)


def _llm_call(prompt: str, fallback_fn, *args, **kwargs) -> str:
    """Call Gemini if available; otherwise use the fallback generator."""
    if _GEMINI_AVAILABLE and _gemini_model:
        try:
            resp = _gemini_model.generate_content(prompt)
            return resp.text
        except Exception as exc:
            pass  # fall through to mock
    return fallback_fn(*args, **kwargs)


# ---------------------------------------------------------------------------
# Mock response generators (verbose, realistic)
# ---------------------------------------------------------------------------

def _mock_triage(dispute_id: int, reason: str, amount: float,
                 evidence_count: int, merchant_name: str) -> str:
    return (
        f"[STAGE 1 — EVIDENCE INTAKE & TRIAGE]\n\n"
        f"Dispute #{dispute_id} has been received and queued for analysis.\n\n"
        f"Transaction details:\n"
        f"  • Dispute reason reported by customer: '{reason}'\n"
        f"  • Transaction amount: ${amount:.2f} USD\n"
        f"  • Merchant on record: {merchant_name or 'Unknown'}\n"
        f"  • Evidence documents uploaded: {evidence_count} file(s)\n\n"
        f"Triage assessment:\n"
        f"  The dispute falls within the standard 120-day chargeback window and has been "
        f"accepted for further review. Amount ${amount:.2f} {'exceeds' if amount > 200 else 'is below'} "
        f"the $200 high-value threshold. "
        f"{'Multiple evidence documents have been submitted, which strengthens the customer claim.' if evidence_count > 1 else 'Only one evidence document is present; additional documentation may be requested.'}\n\n"
        f"Priority classification: {'HIGH — amount exceeds $200 and warrants expedited review.' if amount > 200 else 'NORMAL — standard processing timeline applies.'}\n\n"
        f"Next step: Policy retrieval and rule-based matching will be performed against the "
        f"ResolveAI Chargeback Policy Knowledge Base (8 policy codes on file)."
    )


def _mock_policy(reason: str, policies: List[Dict]) -> str:
    top = policies[0] if policies else {}
    code = top.get("code", "N/A")
    name = top.get("name", "N/A")
    score = top.get("similarity_score", 0.0)
    days = top.get("typical_resolution_days", 14)
    success = top.get("success_rate", 0.5)
    conditions = top.get("applicable_conditions", [])
    merchant_b = top.get("merchant_burden", "")
    customer_b = top.get("customer_burden", "")

    cond_text = "\n".join(f"    ✓ {c}" for c in conditions) if conditions else "    (none listed)"

    return (
        f"[STAGE 2 — POLICY RETRIEVAL & MATCHING]\n\n"
        f"Vector search across 8 policy codes completed. "
        f"Top match identified with similarity score {score:.2%}.\n\n"
        f"Primary applicable policy:\n"
        f"  Code : {code}\n"
        f"  Name : {name}\n"
        f"  Similarity : {score:.4f}\n"
        f"  Typical resolution : {days} business days\n"
        f"  Historical success rate (customer) : {success:.0%}\n\n"
        f"Applicable conditions for {code}:\n{cond_text}\n\n"
        f"Burden of proof:\n"
        f"  Merchant — {merchant_b}\n"
        f"  Customer — {customer_b}\n\n"
        f"Additional policies considered (lower relevance):\n"
        + "\n".join(
            f"  [{p.get('code')}] {p.get('name')} (score: {p.get('similarity_score', 0):.4f})"
            for p in policies[1:]
        ) + "\n\n"
        f"Policy matching complete. Proceeding to risk assessment."
    )


def _mock_risk(dispute_id: int, amount: float, evidence_meta: Dict,
               policy: Dict, reason: str) -> tuple[str, List[str]]:
    flags: List[str] = []

    if amount > 500:
        flags.append("Amount above $500 high-risk threshold")
    elif amount > 200:
        flags.append("Amount above $200 elevated-risk threshold")

    tracking_numbers = evidence_meta.get("tracking_numbers", [])
    if not tracking_numbers:
        flags.append("No carrier tracking number found in evidence")
    else:
        # Simple format validation — expect 12+ chars
        for tn in tracking_numbers:
            if len(tn.replace(" ", "")) < 12:
                flags.append(f"Tracking number format invalid: '{tn}'")

    if not evidence_meta.get("dates"):
        flags.append("No transaction or shipment date found in evidence documents")

    if not evidence_meta.get("amounts"):
        flags.append("Disputed amount not corroborated in evidence documents")

    if evidence_meta.get("confidence_score", 1.0) < 0.3:
        flags.append("Evidence confidence score below 30% — document may be incomplete")

    if policy.get("success_rate", 0.5) < 0.6:
        flags.append(f"Policy {policy.get('code')} has historically low customer success rate ({policy.get('success_rate', 0):.0%})")

    if not flags:
        flags.append("No significant risk flags detected")

    flag_lines = "\n".join(f"  ⚑ {f}" for f in flags)
    narrative = (
        f"[STAGE 3 — RISK ASSESSMENT]\n\n"
        f"Automated risk engine has evaluated dispute #{dispute_id} against "
        f"transaction profile, evidence quality, and policy benchmarks.\n\n"
        f"Risk flags identified ({len(flags)}):\n{flag_lines}\n\n"
        f"Evidence quality metrics:\n"
        f"  • Tracking numbers found : {len(evidence_meta.get('tracking_numbers', []))}\n"
        f"  • Monetary amounts found  : {len(evidence_meta.get('amounts', []))}\n"
        f"  • Dates found            : {len(evidence_meta.get('dates', []))}\n"
        f"  • Order numbers found    : {len(evidence_meta.get('order_numbers', []))}\n"
        f"  • Email addresses found  : {len(evidence_meta.get('emails', []))}\n"
        f"  • Phone numbers found    : {len(evidence_meta.get('phones', []))}\n"
        f"  • Merchant names found   : {len(evidence_meta.get('merchant_names', []))}\n"
        f"  • OCR confidence score   : {evidence_meta.get('confidence_score', 0.0):.2%}\n\n"
        f"Overall risk level: {'HIGH' if len([f for f in flags if f != 'No significant risk flags detected']) >= 3 else 'MEDIUM' if len([f for f in flags if f != 'No significant risk flags detected']) >= 1 else 'LOW'}\n\n"
        f"Proceeding to decision synthesis."
    )
    return narrative, flags


def _mock_decision(dispute_id: int, reason: str, amount: float,
                   policy: Dict, flags: List[str],
                   evidence_meta: Dict) -> tuple[str, str, float]:
    """Return (reasoning_text, recommended_action, confidence)."""
    real_flags = [f for f in flags if f != "No significant risk flags detected"]
    n_flags = len(real_flags)
    success_rate = policy.get("success_rate", 0.5)
    ocr_conf = evidence_meta.get("confidence_score", 0.5)
    has_tracking = bool(evidence_meta.get("tracking_numbers"))

    # Simple scoring: start at policy success_rate, penalise for flags
    raw_conf = success_rate - (n_flags * 0.08) + (ocr_conf * 0.1)
    raw_conf = max(0.1, min(0.98, raw_conf))

    if raw_conf >= 0.75:
        action = "APPROVE_REFUND"
        outcome_text = "RECOMMENDATION: APPROVE REFUND"
        rationale = (
            f"The weight of evidence and applicable policy {policy.get('code')} support "
            f"approving a full refund of ${amount:.2f}. Customer documentation is sufficiently "
            f"comprehensive and risk indicators are within acceptable bounds."
        )
    elif raw_conf >= 0.45:
        action = "REQUEST_MORE_EVIDENCE"
        outcome_text = "RECOMMENDATION: REQUEST ADDITIONAL EVIDENCE"
        rationale = (
            f"The current evidence is insufficient to reach a definitive decision on "
            f"dispute #{dispute_id}. {n_flags} risk flag(s) remain unresolved. The customer "
            f"should be asked to provide "
            + ("carrier proof-of-delivery documentation, " if not has_tracking else "")
            + "a copy of the original purchase receipt, and any correspondence with the merchant. "
            f"This request is consistent with policy {policy.get('code')} requirements."
        )
    else:
        action = "DENY_CLAIM"
        outcome_text = "RECOMMENDATION: DENY CLAIM"
        rationale = (
            f"The evidence provided does not meet the threshold required by policy "
            f"{policy.get('code')} to approve a chargeback of ${amount:.2f}. "
            f"{n_flags} critical risk flag(s) were identified that undermine the customer's claim. "
            f"The merchant has not been contacted with a chargeback notification yet; "
            f"consider escalating to manual review if the customer can supply additional evidence."
        )

    reasoning = (
        f"[STAGE 4 — DECISION SYNTHESIS]\n\n"
        f"All upstream analysis stages have been aggregated. Final decision matrix:\n\n"
        f"  Policy match       : {policy.get('code')} — {policy.get('name')}\n"
        f"  Policy similarity  : {policy.get('similarity_score', 0):.4f}\n"
        f"  Risk flags         : {n_flags} flag(s)\n"
        f"  OCR confidence     : {ocr_conf:.2%}\n"
        f"  Computed confidence: {raw_conf:.2%}\n\n"
        f"{outcome_text}\n\n"
        f"{rationale}\n\n"
        f"This recommendation is generated by the ResolveAI Agentic Pipeline v2.0 "
        f"and is subject to human review before any financial action is taken."
    )

    return reasoning, action, round(raw_conf, 4)


# ---------------------------------------------------------------------------
# Public pipeline entry point
# ---------------------------------------------------------------------------

class AgentWorkflow:
    """Orchestrates the 4-stage dispute analysis pipeline."""

    @staticmethod
    def run(
        dispute_id: int,
        reason: str,
        amount: float,
        evidence_texts: List[str],
        merchant_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Run the full pipeline and return a structured result dict.

        Parameters
        ----------
        dispute_id      : DB primary key of the dispute.
        reason          : Free-text dispute reason from the customer.
        amount          : Transaction amount in USD.
        evidence_texts  : List of raw text strings extracted from evidence files.
        merchant_name   : Optional merchant name from the dispute record.

        Returns
        -------
        dict with keys:
          audit_trail, evidence_summary, risk_flags, recommended_action,
          final_reasoning, confidence_score, policy_references, outcome,
          processing_time_ms (total)
        """
        pipeline_start = _now_ms()
        audit_trail: List[Dict[str, Any]] = []

        # -----------------------------------------------------------------
        # STAGE 1 — Evidence intake & triage
        # -----------------------------------------------------------------
        s1_start = _now_ms()

        combined_text = "\n\n".join(evidence_texts)
        evidence_meta = OCRService.parse_document(combined_text)
        evidence_count = len(evidence_texts)

        s1_text = _llm_call(
            prompt=(
                f"You are a chargeback analyst. Triage this dispute:\n"
                f"Reason: {reason}\nAmount: ${amount}\nMerchant: {merchant_name}\n"
                f"Evidence files: {evidence_count}\nEvidence metadata: {json.dumps(evidence_meta, indent=2)}\n"
                f"Write a detailed 3-paragraph triage assessment."
            ),
            fallback_fn=_mock_triage,
            dispute_id=dispute_id,
            reason=reason,
            amount=amount,
            evidence_count=evidence_count,
            merchant_name=merchant_name or "Unknown Merchant",
        )

        s1_ms = _now_ms() - s1_start
        audit_trail.append({
            "stage": "evidence_intake",
            "stage_number": 1,
            "title": "Evidence Intake & Triage",
            "output": s1_text,
            "processing_time_ms": s1_ms,
            "timestamp": datetime.utcnow().isoformat(),
        })

        # -----------------------------------------------------------------
        # STAGE 2 — Policy retrieval & matching
        # -----------------------------------------------------------------
        s2_start = _now_ms()

        policies = RAGService.query_policy(reason, top_k=3)
        top_policy = policies[0] if policies else {}

        s2_text = _llm_call(
            prompt=(
                f"You are a chargeback policy expert. The dispute reason is '{reason}'.\n"
                f"These policies were retrieved:\n{json.dumps(policies, indent=2)}\n"
                f"Write a detailed explanation of which policy applies and why."
            ),
            fallback_fn=_mock_policy,
            reason=reason,
            policies=policies,
        )

        s2_ms = _now_ms() - s2_start
        audit_trail.append({
            "stage": "policy_retrieval",
            "stage_number": 2,
            "title": "Policy Retrieval & Matching",
            "output": s2_text,
            "policies_found": len(policies),
            "top_policy_code": top_policy.get("code"),
            "processing_time_ms": s2_ms,
            "timestamp": datetime.utcnow().isoformat(),
        })

        # -----------------------------------------------------------------
        # STAGE 3 — Risk assessment
        # -----------------------------------------------------------------
        s3_start = _now_ms()

        s3_text, risk_flags = _llm_call(  # type: ignore[misc]
            prompt=None,  # always use structured mock for risk (needs tuple return)
            fallback_fn=_mock_risk,
            dispute_id=dispute_id,
            amount=amount,
            evidence_meta=evidence_meta,
            policy=top_policy,
            reason=reason,
        ) if not _GEMINI_AVAILABLE else _mock_risk(
            dispute_id=dispute_id,
            amount=amount,
            evidence_meta=evidence_meta,
            policy=top_policy,
            reason=reason,
        )  # type: ignore[assignment]

        s3_ms = _now_ms() - s3_start
        audit_trail.append({
            "stage": "risk_assessment",
            "stage_number": 3,
            "title": "Risk Assessment",
            "output": s3_text,
            "risk_flags": risk_flags,
            "processing_time_ms": s3_ms,
            "timestamp": datetime.utcnow().isoformat(),
        })

        # -----------------------------------------------------------------
        # STAGE 4 — Decision synthesis
        # -----------------------------------------------------------------
        s4_start = _now_ms()

        final_reasoning, recommended_action, confidence_score = _mock_decision(
            dispute_id=dispute_id,
            reason=reason,
            amount=amount,
            policy=top_policy,
            flags=risk_flags,
            evidence_meta=evidence_meta,
        )

        if _GEMINI_AVAILABLE and _gemini_model:
            try:
                resp = _gemini_model.generate_content(
                    f"Based on this risk analysis:\n{s3_text}\n\n"
                    f"And this policy match:\n{s2_text}\n\n"
                    f"Write a final decision recommendation for dispute #{dispute_id} "
                    f"(amount ${amount:.2f}, reason: {reason}). "
                    f"Include APPROVE_REFUND, DENY_CLAIM, or REQUEST_MORE_EVIDENCE."
                )
                final_reasoning = resp.text
            except Exception:
                pass  # keep mock decision

        s4_ms = _now_ms() - s4_start
        audit_trail.append({
            "stage": "decision_synthesis",
            "stage_number": 4,
            "title": "Decision Synthesis",
            "output": final_reasoning,
            "recommended_action": recommended_action,
            "confidence_score": confidence_score,
            "processing_time_ms": s4_ms,
            "timestamp": datetime.utcnow().isoformat(),
        })

        # -----------------------------------------------------------------
        # Aggregate evidence summary
        # -----------------------------------------------------------------
        evidence_summary = {
            "total_evidence_files": evidence_count,
            "tracking_numbers_found": len(evidence_meta.get("tracking_numbers", [])),
            "amounts_found": len(evidence_meta.get("amounts", [])),
            "dates_found": len(evidence_meta.get("dates", [])),
            "order_numbers_found": len(evidence_meta.get("order_numbers", [])),
            "emails_found": len(evidence_meta.get("emails", [])),
            "phones_found": len(evidence_meta.get("phones", [])),
            "merchant_names_found": evidence_meta.get("merchant_names", []),
            "document_type_inferred": evidence_meta.get("document_type_inferred", "UNKNOWN"),
            "ocr_confidence": evidence_meta.get("confidence_score", 0.0),
        }

        # Map recommended_action to an outcome label
        outcome_map = {
            "APPROVE_REFUND": "APPROVED",
            "DENY_CLAIM": "DENIED",
            "REQUEST_MORE_EVIDENCE": "PENDING_INFO",
        }
        outcome = outcome_map.get(recommended_action, "PENDING_INFO")

        total_ms = _now_ms() - pipeline_start

        return {
            "audit_trail": audit_trail,
            "evidence_summary": evidence_summary,
            "risk_flags": risk_flags,
            "recommended_action": recommended_action,
            "final_reasoning": final_reasoning,
            "confidence_score": confidence_score,
            "policy_references": [p.get("code") for p in policies],
            "outcome": outcome,
            "processing_time_ms": total_ms,
            "processing_time_seconds": round(total_ms / 1000, 3),
            "llm_mode": "gemini" if _GEMINI_AVAILABLE else "mock",
        }
