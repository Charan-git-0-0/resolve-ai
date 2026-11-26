"""
RAG (Retrieval-Augmented Generation) policy engine for ResolveAI.

Maintains a knowledge base of chargeback / dispute policy codes and uses
keyword + token-overlap similarity to match a dispute's reason text to the
most relevant policy.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------------
# Policy knowledge base  — 8 policies
# ---------------------------------------------------------------------------

POLICY_KNOWLEDGE_BASE: List[Dict[str, Any]] = [
    {
        "code": "C401",
        "name": "Item Not Received",
        "description": (
            "Customer claims the purchased item was never delivered. "
            "Applies when the merchant cannot provide verifiable proof of delivery "
            "within the promised timeframe. Tracking data must show successful delivery "
            "to the customer's address; a carrier scan at a facility is insufficient."
        ),
        "keywords": ["not received", "never arrived", "missing package", "not delivered", "no delivery", "item not received", "order missing"],
        "typical_resolution_days": 14,
        "success_rate": 0.72,
        "applicable_conditions": [
            "No proof-of-delivery obtained from carrier",
            "Delivery address mismatch confirmed",
            "Item shipped beyond promised delivery window",
            "Customer filed within 120 days of transaction",
        ],
        "merchant_burden": (
            "Must provide signed proof-of-delivery, carrier tracking confirmation "
            "to the billing address, and shipment date within promised window."
        ),
        "customer_burden": (
            "Must attest item was not received and confirm delivery address was correct."
        ),
    },
    {
        "code": "C402",
        "name": "Unauthorized Transaction",
        "description": (
            "Customer did not authorize the charge. Covers stolen card, account takeover, "
            "and card-not-present fraud scenarios. The issuing bank must verify the "
            "transaction did not originate from the cardholder's device or IP."
        ),
        "keywords": ["unauthorized", "fraud", "stolen card", "did not authorize", "not my transaction", "identity theft", "account takeover"],
        "typical_resolution_days": 10,
        "success_rate": 0.85,
        "applicable_conditions": [
            "Transaction flagged by fraud scoring engine",
            "Card reported lost/stolen prior to transaction date",
            "IP or device fingerprint not matching customer history",
            "Customer filed police report or fraud affidavit",
        ],
        "merchant_burden": (
            "Must provide AVS/CVV match confirmation, 3DS authentication logs, "
            "device fingerprint, and IP geolocation matching customer's billing address."
        ),
        "customer_burden": (
            "Must file a fraud affidavit, report the incident to the issuing bank, "
            "and may be required to provide a police report."
        ),
    },
    {
        "code": "C403",
        "name": "Subscription Cancellation",
        "description": (
            "Customer cancelled a recurring subscription but continued to be charged. "
            "Covers cases where the merchant failed to honor a confirmed cancellation "
            "request within the required timeframe."
        ),
        "keywords": ["subscription", "recurring", "cancelled", "cancellation", "membership", "auto-renewal", "recurring charge", "ongoing charge"],
        "typical_resolution_days": 7,
        "success_rate": 0.68,
        "applicable_conditions": [
            "Cancellation request was submitted before the billing cycle",
            "Merchant acknowledged cancellation via email or portal",
            "Customer has no ongoing access to the service after cancellation",
            "Charge occurred after cancellation effective date",
        ],
        "merchant_burden": (
            "Must provide cancellation records showing no valid cancellation was "
            "received, or demonstrate the customer continued using the service."
        ),
        "customer_burden": (
            "Must supply cancellation confirmation (email, portal screenshot, ticket ID) "
            "showing request was made before the charge date."
        ),
    },
    {
        "code": "C404",
        "name": "Defective / Not as Described",
        "description": (
            "Item received was materially different from the product description, "
            "counterfeit, or arrived in a damaged / non-functional state. Customer "
            "must have attempted to return the item or contact the merchant first."
        ),
        "keywords": ["defective", "broken", "not as described", "counterfeit", "damaged", "wrong item", "different product", "misrepresented"],
        "typical_resolution_days": 21,
        "success_rate": 0.60,
        "applicable_conditions": [
            "Customer contacted merchant for remedy within 30 days of receipt",
            "Merchant refused return/replacement or failed to respond",
            "Item is materially different (colour, model, size, functionality)",
            "Photo or video evidence of defect provided",
        ],
        "merchant_burden": (
            "Must prove item shipped matched listing description, provide product "
            "photos, and show customer's return request was handled per policy."
        ),
        "customer_burden": (
            "Must document the defect with photos/video, show communication with the "
            "merchant, and confirm item is being returned (or explain why return is impractical)."
        ),
    },
    {
        "code": "C405",
        "name": "Duplicate Charge",
        "description": (
            "Customer was charged more than once for the same transaction. "
            "Typically caused by double-submit errors at POS, gateway retry loops, "
            "or accidental double-clicks on a payment page."
        ),
        "keywords": ["duplicate", "charged twice", "double charge", "billed twice", "duplicate transaction", "same amount twice"],
        "typical_resolution_days": 5,
        "success_rate": 0.90,
        "applicable_conditions": [
            "Two or more charges share the same amount and merchant within 48 hours",
            "Only one authorisation was initiated by the customer",
            "No evidence of two separate purchases",
            "Merchant transaction log shows single-order intent",
        ],
        "merchant_burden": (
            "Must provide transaction logs showing both charges are distinct purchases "
            "with separate order IDs and customer confirmations."
        ),
        "customer_burden": (
            "Must supply bank statement showing both charges and confirm only one "
            "purchase was intended."
        ),
    },
    {
        "code": "C406",
        "name": "Credit Not Processed",
        "description": (
            "Merchant agreed to issue a refund or credit but the customer's account "
            "was never credited. Applies after a confirmed return, cancellation, or "
            "merchant-initiated refund that did not appear on the statement."
        ),
        "keywords": ["refund not received", "credit not processed", "promised refund", "return credit", "credit not posted", "refund pending"],
        "typical_resolution_days": 10,
        "success_rate": 0.80,
        "applicable_conditions": [
            "Merchant issued a refund confirmation or RMA number",
            "More than 10 business days have passed since refund was promised",
            "Customer's statement shows no corresponding credit",
            "Item returned and delivery confirmed by carrier",
        ],
        "merchant_burden": (
            "Must provide refund transaction ID and timestamp proving the credit "
            "was issued to the correct card within a reasonable period."
        ),
        "customer_burden": (
            "Must supply refund confirmation from the merchant and bank statement "
            "showing the credit is absent."
        ),
    },
    {
        "code": "C407",
        "name": "Quality Dispute",
        "description": (
            "Service or product delivered did not meet the quality standards "
            "explicitly or implicitly promised at the time of purchase. Distinct "
            "from C404 in that the item or service was delivered but its quality "
            "was substantially below acceptable standards."
        ),
        "keywords": ["poor quality", "bad quality", "not satisfied", "below standard", "unacceptable quality", "quality issue", "substandard"],
        "typical_resolution_days": 21,
        "success_rate": 0.50,
        "applicable_conditions": [
            "Customer raised quality concern with merchant and was denied remedy",
            "Quality deficiency is objectively verifiable (photos, lab test, expert opinion)",
            "Purchase occurred within 180 days",
            "Service/product specification was explicitly stated at point of sale",
        ],
        "merchant_burden": (
            "Must demonstrate that the product/service met all stated specifications "
            "and that the customer's quality claim is subjective or unsubstantiated."
        ),
        "customer_burden": (
            "Must provide objective evidence of quality shortfall and demonstrate "
            "that the merchant was contacted and refused to remedy the situation."
        ),
    },
    {
        "code": "C408",
        "name": "Cancelled Hotel / Travel Reservation",
        "description": (
            "Customer cancelled a hotel, flight, or travel booking within the "
            "provider's stated cancellation window, or the booking was cancelled by "
            "the provider, yet the charge was not reversed."
        ),
        "keywords": ["hotel cancellation", "travel cancellation", "flight cancelled", "reservation cancelled", "booking cancelled", "hotel refund", "airbnb cancel", "vrbo cancel"],
        "typical_resolution_days": 14,
        "success_rate": 0.65,
        "applicable_conditions": [
            "Cancellation was made within the merchant's stated free-cancellation window",
            "Provider cancelled the booking unilaterally without a full refund",
            "Cancellation confirmation was received but charge was not reversed",
            "Force-majeure or government travel restriction caused cancellation",
        ],
        "merchant_burden": (
            "Must prove the cancellation was outside the stated window or that the "
            "customer agreed to a non-refundable rate at booking."
        ),
        "customer_burden": (
            "Must supply booking confirmation, cancellation confirmation or proof of "
            "provider cancellation, and show the charge was not reversed."
        ),
    },
]


def _tokenize(text: str) -> set[str]:
    """Lower-case word tokenizer."""
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _keyword_hits(query_tokens: set[str], keywords: list[str]) -> int:
    """Count how many policy keyword phrases have at least one token match."""
    hits = 0
    for phrase in keywords:
        phrase_tokens = _tokenize(phrase)
        if phrase_tokens & query_tokens:
            hits += 1
    return hits


def _jaccard(a: set[str], b: set[str]) -> float:
    if not a and not b:
        return 0.0
    return len(a & b) / len(a | b)


class RAGService:
    """Policy retrieval service using keyword + Jaccard similarity."""

    _knowledge_base = POLICY_KNOWLEDGE_BASE

    @classmethod
    def query_policy(cls, reason: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """
        Return the top-k most relevant policies for the given dispute reason string.
        Each result includes a `similarity_score` in [0, 1].
        """
        query_tokens = _tokenize(reason)
        scored: List[tuple[float, Dict[str, Any]]] = []

        for policy in cls._knowledge_base:
            kw_hits = _keyword_hits(query_tokens, policy["keywords"])
            keyword_score = kw_hits / max(len(policy["keywords"]), 1)

            # Jaccard against flattened policy text
            policy_text = " ".join(policy["keywords"]) + " " + policy["description"]
            policy_tokens = _tokenize(policy_text)
            jaccard = _jaccard(query_tokens, policy_tokens)

            # Weighted blend: keywords matter more
            similarity = round(0.65 * keyword_score + 0.35 * jaccard, 4)

            result = {
                "code": policy["code"],
                "name": policy["name"],
                "description": policy["description"],
                "typical_resolution_days": policy["typical_resolution_days"],
                "success_rate": policy["success_rate"],
                "applicable_conditions": policy["applicable_conditions"],
                "merchant_burden": policy["merchant_burden"],
                "customer_burden": policy["customer_burden"],
                "similarity_score": similarity,
            }
            scored.append((similarity, result))

        scored.sort(key=lambda x: x[0], reverse=True)
        return [r for _, r in scored[:top_k]]

    @classmethod
    def get_policy_by_code(cls, code: str) -> Optional[Dict[str, Any]]:
        """Return a single policy dict by its code, or None."""
        for policy in cls._knowledge_base:
            if policy["code"].upper() == code.upper():
                return {
                    "code": policy["code"],
                    "name": policy["name"],
                    "description": policy["description"],
                    "typical_resolution_days": policy["typical_resolution_days"],
                    "success_rate": policy["success_rate"],
                    "applicable_conditions": policy["applicable_conditions"],
                    "merchant_burden": policy["merchant_burden"],
                    "customer_burden": policy["customer_burden"],
                    "similarity_score": 1.0,
                }
        return None

    @classmethod
    def get_all_policies(cls) -> List[Dict[str, Any]]:
        """Return every policy in the knowledge base."""
        return [
            {
                "code": p["code"],
                "name": p["name"],
                "description": p["description"],
                "typical_resolution_days": p["typical_resolution_days"],
                "success_rate": p["success_rate"],
                "applicable_conditions": p["applicable_conditions"],
                "merchant_burden": p["merchant_burden"],
                "customer_burden": p["customer_burden"],
            }
            for p in cls._knowledge_base
        ]
