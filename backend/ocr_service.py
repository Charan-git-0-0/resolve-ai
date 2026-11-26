"""
OCR and entity-extraction service for ResolveAI.

In production this would call a real OCR engine (e.g. Google Document AI).
Here we use rich regex patterns to extract as many entities as possible from
raw text, returning structured metadata with a confidence score.
"""

from __future__ import annotations

import re
from typing import Any, Dict, Optional


# ---------------------------------------------------------------------------
# Regex patterns
# ---------------------------------------------------------------------------

_PATTERNS = {
    # Tracking numbers: UPS (1Z…), FedEx (12/15/20 digit), USPS (20/22/26/30 digit)
    "tracking_numbers": [
        r"\b1Z[A-Z0-9]{16}\b",                              # UPS
        r"\b\d{12}(?:\d{3})?\b",                            # FedEx 12 or 15
        r"\b\d{20,22}\b",                                   # USPS / FedEx 20-22
        r"\b\d{26}\b",                                      # USPS 26
        r"\b\d{30}\b",                                      # USPS 30
        r"\bRR\d{9}[A-Z]{2}\b",                             # international registered
    ],
    # Monetary amounts: $1,234.56 / USD 1234.56 / 1234.56 USD
    "amounts": [
        r"\$\s?\d{1,3}(?:,\d{3})*(?:\.\d{2})?",
        r"USD\s?\d{1,3}(?:,\d{3})*(?:\.\d{2})?",
        r"\d{1,3}(?:,\d{3})*(?:\.\d{2})?\s?USD",
    ],
    # Dates: MM/DD/YYYY, DD-Mon-YYYY, YYYY-MM-DD, Month DD YYYY
    "dates": [
        r"\b\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}\b",
        r"\b\d{4}-\d{2}-\d{2}\b",
        r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{1,2},?\s+\d{4}\b",
        r"\b\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}\b",
    ],
    # Order / invoice numbers
    "order_numbers": [
        r"\b(?:order|invoice|inv|ref|reference|confirmation|txn|transaction)[#\s:\-]*([A-Z0-9\-]{5,20})\b",
        r"\b#([A-Z0-9\-]{6,20})\b",
        r"\bORD-?\d{5,10}\b",
        r"\bINV-?\d{5,10}\b",
    ],
    # Email addresses
    "emails": [
        r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b",
    ],
    # Phone numbers (US-centric, international handled too)
    "phones": [
        r"\+?1?\s*[-.]?\s*\(?\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{4}",
        r"\+\d{1,3}[\s\-]?\d{2,4}[\s\-]?\d{2,4}[\s\-]?\d{2,4}",
    ],
    # Merchant name heuristics: "Sold by:", "Merchant:", "Store:", "From:"
    "merchant_names": [
        r"(?:sold\s+by|merchant|store|retailer|vendor|from|payee|billed\s+by)\s*[:\-]?\s*([A-Za-z0-9\s&',.\-]{3,50})",
    ],
}

# Keywords that help infer document type
_DOC_TYPE_SIGNALS = {
    "CARRIER_PROOF": [
        "tracking", "shipment", "shipped", "delivered", "carrier", "fedex", "ups", "usps",
        "dhl", "proof of delivery", "package", "parcel", "transit",
    ],
    "RECEIPT": [
        "receipt", "subtotal", "total", "tax", "quantity", "item", "order", "purchase",
        "invoice", "payment", "charge", "amount due",
    ],
    "BANK_STATEMENT": [
        "statement", "account balance", "deposit", "withdrawal", "credit", "debit",
        "transaction history", "available balance", "opening balance", "closing balance",
    ],
    "EMAIL": [
        "subject:", "from:", "to:", "cc:", "sent:", "reply", "dear customer",
        "thank you for", "support ticket", "re:", "fwd:",
    ],
}


def _find_all(text: str, pattern_list: list[str]) -> list[str]:
    results = []
    for pat in pattern_list:
        for m in re.finditer(pat, text, re.IGNORECASE):
            val = (m.group(1) if m.lastindex else m.group(0)).strip()
            if val and val not in results:
                results.append(val)
    return results


def _infer_document_type(text: str) -> str:
    text_lower = text.lower()
    scores = {doc_type: 0 for doc_type in _DOC_TYPE_SIGNALS}
    for doc_type, signals in _DOC_TYPE_SIGNALS.items():
        for signal in signals:
            if signal in text_lower:
                scores[doc_type] += 1
    best = max(scores, key=scores.get)
    # Only return a specific type if at least 1 signal matched
    return best if scores[best] > 0 else "UNKNOWN"


def _compute_confidence(metadata: dict) -> float:
    """
    Confidence grows with each class of entity found.
    Max 1.0, each of 7 entity types contributes ~0.14.
    """
    entity_fields = [
        "tracking_numbers", "amounts", "dates",
        "order_numbers", "emails", "phones", "merchant_names",
    ]
    found = sum(1 for f in entity_fields if metadata.get(f))
    score = round(min(found / len(entity_fields), 1.0), 3)
    return score


class OCRService:
    """
    Entity extraction service. Processes raw text (from a real OCR engine or
    directly uploaded text) and returns a structured metadata dict.
    """

    @staticmethod
    def parse_document(text: str) -> Dict[str, Any]:
        """
        Parse raw document text and extract structured entities.

        Returns a dict with:
          - tracking_numbers, amounts, dates, order_numbers, emails,
            phones, merchant_names
          - document_type_inferred
          - confidence_score
          - raw_text_length
        """
        text = text or ""

        tracking_numbers = _find_all(text, _PATTERNS["tracking_numbers"])
        amounts = _find_all(text, _PATTERNS["amounts"])
        dates = _find_all(text, _PATTERNS["dates"])
        order_numbers = _find_all(text, _PATTERNS["order_numbers"])
        emails = _find_all(text, _PATTERNS["emails"])
        phones = _find_all(text, _PATTERNS["phones"])
        merchant_names = _find_all(text, _PATTERNS["merchant_names"])
        doc_type = _infer_document_type(text)

        metadata: Dict[str, Any] = {
            "tracking_numbers": tracking_numbers,
            "amounts": amounts,
            "dates": dates,
            "order_numbers": order_numbers,
            "emails": emails,
            "phones": phones,
            "merchant_names": merchant_names,
            "document_type_inferred": doc_type,
            "raw_text_length": len(text),
        }
        metadata["confidence_score"] = _compute_confidence(metadata)
        return metadata

    @staticmethod
    def extract_text_from_file(file_path: str) -> str:
        """
        In production, call Document AI / Tesseract here.
        For now, attempt to read the file as plain text.
        """
        try:
            with open(file_path, "r", encoding="utf-8", errors="replace") as fh:
                return fh.read()
        except Exception:
            return ""
