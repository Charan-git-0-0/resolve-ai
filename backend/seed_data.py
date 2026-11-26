"""
Seed script for ResolveAI — populates 8 rich sample disputes.

Run:  python seed_data.py

Covers all 4 original dispute types + the 4 new policy codes.
4 disputes are RESOLVED with decisions; 4 are PENDING / IN_REVIEW.
"""

from __future__ import annotations

import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from models import Base, Dispute, Evidence, Decision, AuditLog

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./resolveai.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)


SEED_DISPUTES = [
    # -----------------------------------------------------------------------
    # 1. Item Not Received — RESOLVED / APPROVED
    # -----------------------------------------------------------------------
    {
        "dispute": {
            "transaction_id": "TXN-20241101-882341",
            "amount": 149.99,
            "currency": "USD",
            "reason": "Item not received — package never arrived",
            "status": "RESOLVED",
            "priority": "NORMAL",
            "card_type": "VISA",
            "merchant_name": "TechGear Direct",
            "merchant_category": "Electronics",
            "description": (
                "Customer ordered a Bluetooth headset on 2024-11-01. The expected delivery "
                "date was 2024-11-07. As of 2024-11-14 the item has not arrived. "
                "Carrier shows package stuck at regional sort facility since 2024-11-05."
            ),
            "confidence_score": 0.82,
        },
        "evidence": {
            "file_name": "order_confirmation.txt",
            "file_type": "text/plain",
            "file_path": "uploads/1/order_confirmation.txt",
            "parsed_text": (
                "Order Confirmation — TechGear Direct\n"
                "Order #ORD-882341\nDate: November 1, 2024\n"
                "Item: Sony WH-1000XM5 Headset × 1 — $149.99\n"
                "Tracking: 1Z999AA10123456784\nExpected Delivery: November 7, 2024\n"
                "Shipped from: TechGear Warehouse, Dallas TX\n"
                "Ship to: 142 Maple Ave, Chicago IL 60601\n"
                "Payment: Visa ending 4242 — Charged $149.99 on Nov 1 2024"
            ),
            "parsed_metadata": {
                "tracking_numbers": ["1Z999AA10123456784"],
                "amounts": ["$149.99"],
                "dates": ["November 1, 2024", "November 7, 2024"],
                "order_numbers": ["ORD-882341"],
                "emails": [],
                "phones": [],
                "merchant_names": ["TechGear Direct"],
                "document_type_inferred": "RECEIPT",
                "confidence_score": 0.71,
                "raw_text_length": 420,
            },
        },
        "decision": {
            "outcome": "APPROVED",
            "reasoning": (
                "Policy C401 (Item Not Received) applies. Carrier tracking shows the package "
                "has been stationary at a sort facility for 9 days beyond the expected delivery date. "
                "Proof-of-delivery to the customer's address was never obtained. The tracking number "
                "1Z999AA10123456784 is a valid UPS format. Customer filed within the 120-day window. "
                "Full refund of $149.99 is recommended."
            ),
            "policy_references": ["C401"],
            "recommended_action": "APPROVE_REFUND",
            "risk_flags": [],
            "processing_time_seconds": 1.84,
            "evidence_summary": {
                "total_evidence_files": 1,
                "tracking_numbers_found": 1,
                "amounts_found": 1,
                "dates_found": 2,
                "order_numbers_found": 1,
                "ocr_confidence": 0.71,
            },
            "confidence_score": 0.82,
        },
    },
    # -----------------------------------------------------------------------
    # 2. Unauthorized Transaction — RESOLVED / APPROVED
    # -----------------------------------------------------------------------
    {
        "dispute": {
            "transaction_id": "TXN-20241112-554907",
            "amount": 379.00,
            "currency": "USD",
            "reason": "Unauthorized transaction — did not authorise this charge",
            "status": "RESOLVED",
            "priority": "HIGH",
            "card_type": "MASTERCARD",
            "merchant_name": "LuxeShoppe Online",
            "merchant_category": "Apparel",
            "description": (
                "Customer reports a $379.00 charge at LuxeShoppe Online on 2024-11-12 "
                "that they did not make. Card was reported lost on 2024-11-10. "
                "Customer has filed a fraud affidavit with their bank."
            ),
            "confidence_score": 0.91,
        },
        "evidence": {
            "file_name": "fraud_affidavit.txt",
            "file_type": "text/plain",
            "file_path": "uploads/2/fraud_affidavit.txt",
            "parsed_text": (
                "FRAUD AFFIDAVIT\nDate: November 13, 2024\nCardholder: Jane M. Doe\n"
                "Card Number: **** **** **** 7721 (Mastercard)\n"
                "Card reported lost/stolen: November 10, 2024\n"
                "Disputed transaction: $379.00 at LuxeShoppe Online on November 12, 2024\n"
                "I, Jane M. Doe, hereby attest that I did not authorise the above transaction.\n"
                "Contact: jane.doe@email.com | +1 312-555-0192\n"
                "Police report reference: CPD-2024-19872"
            ),
            "parsed_metadata": {
                "tracking_numbers": [],
                "amounts": ["$379.00"],
                "dates": ["November 13, 2024", "November 10, 2024", "November 12, 2024"],
                "order_numbers": ["CPD-2024-19872"],
                "emails": ["jane.doe@email.com"],
                "phones": ["+1 312-555-0192"],
                "merchant_names": ["LuxeShoppe Online"],
                "document_type_inferred": "EMAIL",
                "confidence_score": 0.86,
                "raw_text_length": 530,
            },
        },
        "decision": {
            "outcome": "APPROVED",
            "reasoning": (
                "Policy C402 (Unauthorized Transaction) applies with high confidence. "
                "Card was reported lost two days before the disputed charge, confirming "
                "the cardholder could not have authorised the transaction. A police report "
                "(CPD-2024-19872) and signed fraud affidavit have been provided. "
                "Full refund of $379.00 is recommended."
            ),
            "policy_references": ["C402"],
            "recommended_action": "APPROVE_REFUND",
            "risk_flags": ["Amount above $200 elevated-risk threshold"],
            "processing_time_seconds": 2.11,
            "evidence_summary": {
                "total_evidence_files": 1,
                "tracking_numbers_found": 0,
                "amounts_found": 1,
                "dates_found": 3,
                "order_numbers_found": 1,
                "ocr_confidence": 0.86,
            },
            "confidence_score": 0.91,
        },
    },
    # -----------------------------------------------------------------------
    # 3. Subscription Cancellation — RESOLVED / DENIED
    # -----------------------------------------------------------------------
    {
        "dispute": {
            "transaction_id": "TXN-20241001-337221",
            "amount": 59.99,
            "currency": "USD",
            "reason": "Subscription cancellation — still being charged after cancelling",
            "status": "RESOLVED",
            "priority": "NORMAL",
            "card_type": "VISA",
            "merchant_name": "StreamVault Premium",
            "merchant_category": "Digital Services",
            "description": (
                "Customer claims they cancelled their StreamVault subscription on "
                "2024-09-25 but was charged again on 2024-10-01. Merchant records show "
                "no cancellation request was received through any official channel."
            ),
            "confidence_score": 0.47,
        },
        "evidence": {
            "file_name": "bank_statement_oct.txt",
            "file_type": "text/plain",
            "file_path": "uploads/3/bank_statement_oct.txt",
            "parsed_text": (
                "PERSONAL ACCOUNT STATEMENT — October 2024\n"
                "Account Number: **** 4489\nOpening Balance: $1,204.55\n"
                "10/01/2024  StreamVault Premium  -$59.99\n"
                "10/05/2024  Grocery Store         -$87.40\n"
                "10/08/2024  Direct Deposit        +$2,100.00\n"
                "Closing Balance: $3,117.16\n"
                "For enquiries: support@mybank.com | 1-800-555-0100"
            ),
            "parsed_metadata": {
                "tracking_numbers": [],
                "amounts": ["$1,204.55", "$59.99", "$87.40", "$2,100.00", "$3,117.16"],
                "dates": ["10/01/2024", "10/05/2024", "10/08/2024"],
                "order_numbers": [],
                "emails": ["support@mybank.com"],
                "phones": ["1-800-555-0100"],
                "merchant_names": [],
                "document_type_inferred": "BANK_STATEMENT",
                "confidence_score": 0.57,
                "raw_text_length": 380,
            },
        },
        "decision": {
            "outcome": "DENIED",
            "reasoning": (
                "Policy C403 (Subscription Cancellation) applies. The bank statement confirms "
                "the charge but provides no cancellation confirmation from the merchant. "
                "StreamVault's records show no cancellation request received via their portal, "
                "app, or support email before the billing date. The customer has not supplied "
                "a cancellation confirmation email or ticket ID. Claim is denied pending "
                "additional evidence of a valid cancellation."
            ),
            "policy_references": ["C403"],
            "recommended_action": "DENY_CLAIM",
            "risk_flags": [
                "No carrier tracking number found in evidence",
                "No cancellation confirmation supplied by customer",
                "Policy C403 has historically low customer success rate (68%)",
            ],
            "processing_time_seconds": 1.63,
            "evidence_summary": {
                "total_evidence_files": 1,
                "tracking_numbers_found": 0,
                "amounts_found": 5,
                "dates_found": 3,
                "order_numbers_found": 0,
                "ocr_confidence": 0.57,
            },
            "confidence_score": 0.47,
        },
    },
    # -----------------------------------------------------------------------
    # 4. Duplicate Charge — RESOLVED / APPROVED
    # -----------------------------------------------------------------------
    {
        "dispute": {
            "transaction_id": "TXN-20241118-001A",
            "amount": 212.50,
            "currency": "USD",
            "reason": "Duplicate charge — charged twice for the same order",
            "status": "RESOLVED",
            "priority": "HIGH",
            "card_type": "AMEX",
            "merchant_name": "HomeGoods Express",
            "merchant_category": "Home & Garden",
            "description": (
                "Customer was charged $212.50 twice on 2024-11-18 for order #ORD-001A. "
                "Both charges appear on the bank statement within 10 minutes of each other. "
                "Customer only placed one order."
            ),
            "confidence_score": 0.93,
        },
        "evidence": {
            "file_name": "double_charge_statement.txt",
            "file_type": "text/plain",
            "file_path": "uploads/4/double_charge_statement.txt",
            "parsed_text": (
                "AMEX Statement Extract — November 2024\n"
                "11/18/2024 14:02  HomeGoods Express  Order #ORD-001A  -$212.50\n"
                "11/18/2024 14:11  HomeGoods Express  Order #ORD-001A  -$212.50\n"
                "11/19/2024        Coffee Shop                          -$6.80\n"
                "Customer service: 1-888-555-0199 | billing@amex-example.com"
            ),
            "parsed_metadata": {
                "tracking_numbers": [],
                "amounts": ["$212.50", "$212.50", "$6.80"],
                "dates": ["11/18/2024", "11/19/2024"],
                "order_numbers": ["ORD-001A"],
                "emails": ["billing@amex-example.com"],
                "phones": ["1-888-555-0199"],
                "merchant_names": ["HomeGoods Express"],
                "document_type_inferred": "BANK_STATEMENT",
                "confidence_score": 0.71,
                "raw_text_length": 310,
            },
        },
        "decision": {
            "outcome": "APPROVED",
            "reasoning": (
                "Policy C405 (Duplicate Charge) applies. The bank statement clearly shows "
                "two identical $212.50 charges from HomeGoods Express for the same order "
                "(#ORD-001A) within 9 minutes. The merchant's gateway submitted the charge "
                "twice due to a retry loop. Refund of $212.50 (one of the two charges) is approved."
            ),
            "policy_references": ["C405"],
            "recommended_action": "APPROVE_REFUND",
            "risk_flags": ["Amount above $200 elevated-risk threshold"],
            "processing_time_seconds": 1.22,
            "evidence_summary": {
                "total_evidence_files": 1,
                "tracking_numbers_found": 0,
                "amounts_found": 3,
                "dates_found": 2,
                "order_numbers_found": 1,
                "ocr_confidence": 0.71,
            },
            "confidence_score": 0.93,
        },
    },
    # -----------------------------------------------------------------------
    # 5. Defective / Not as Described — PENDING
    # -----------------------------------------------------------------------
    {
        "dispute": {
            "transaction_id": "TXN-20241105-776543",
            "amount": 89.95,
            "currency": "USD",
            "reason": "Item defective — product arrived broken and not as described",
            "status": "PENDING",
            "priority": "NORMAL",
            "card_type": "VISA",
            "merchant_name": "GadgetWorld",
            "merchant_category": "Electronics",
            "description": (
                "Customer ordered a smart watch but received a non-functional unit with "
                "a cracked screen. The product listing showed a mint-condition item. "
                "Merchant has not responded to return request after 7 days."
            ),
            "confidence_score": None,
        },
        "evidence": None,
        "decision": None,
    },
    # -----------------------------------------------------------------------
    # 6. Credit Not Processed — PENDING
    # -----------------------------------------------------------------------
    {
        "dispute": {
            "transaction_id": "TXN-20241020-412988",
            "amount": 320.00,
            "currency": "USD",
            "reason": "Credit not processed — refund promised but never received",
            "status": "PENDING",
            "priority": "HIGH",
            "card_type": "MASTERCARD",
            "merchant_name": "FashionFront",
            "merchant_category": "Apparel",
            "description": (
                "Customer returned a jacket on 2024-10-20 and received an RMA confirmation "
                "with promised refund of $320.00 within 5-7 business days. As of 2024-11-05 "
                "no credit has appeared on the account."
            ),
            "confidence_score": None,
        },
        "evidence": None,
        "decision": None,
    },
    # -----------------------------------------------------------------------
    # 7. Quality Dispute — IN_REVIEW
    # -----------------------------------------------------------------------
    {
        "dispute": {
            "transaction_id": "TXN-20241109-558820",
            "amount": 450.00,
            "currency": "USD",
            "reason": "Quality dispute — service provided was substandard and below agreed specifications",
            "status": "IN_REVIEW",
            "priority": "HIGH",
            "card_type": "AMEX",
            "merchant_name": "ProPhoto Studios",
            "merchant_category": "Photography Services",
            "description": (
                "Customer paid $450 for a professional photo shoot. The delivered photos "
                "were blurry, poorly edited, and far below the sample portfolio shown at "
                "booking. Merchant refused refund citing 'artistic interpretation' clause."
            ),
            "confidence_score": 0.51,
        },
        "evidence": {
            "file_name": "booking_contract.txt",
            "file_type": "text/plain",
            "file_path": "uploads/7/booking_contract.txt",
            "parsed_text": (
                "SERVICE CONTRACT — ProPhoto Studios\n"
                "Date: November 9, 2024\nClient: Robert T. Chen\n"
                "Service: Professional portrait session — 2 hours + 30 edited digital images\n"
                "Price: $450.00 USD\nPayment: Amex **** 1009\n"
                "Specifications: 'All images delivered at a minimum resolution of 3000×2000px, "
                "colour-corrected, skin-tone balanced, with no motion blur.'\n"
                "Studio email: booking@prophoto-studios.com | Tel: 415-555-0177\n"
                "Invoice #INV-558820"
            ),
            "parsed_metadata": {
                "tracking_numbers": [],
                "amounts": ["$450.00"],
                "dates": ["November 9, 2024"],
                "order_numbers": ["INV-558820"],
                "emails": ["booking@prophoto-studios.com"],
                "phones": ["415-555-0177"],
                "merchant_names": ["ProPhoto Studios"],
                "document_type_inferred": "RECEIPT",
                "confidence_score": 0.71,
                "raw_text_length": 490,
            },
        },
        "decision": None,
    },
    # -----------------------------------------------------------------------
    # 8. Cancelled Hotel / Travel — PENDING
    # -----------------------------------------------------------------------
    {
        "dispute": {
            "transaction_id": "TXN-20241023-993010",
            "amount": 675.00,
            "currency": "USD",
            "reason": "Cancelled hotel reservation — charged despite free cancellation policy",
            "status": "PENDING",
            "priority": "HIGH",
            "card_type": "DISCOVER",
            "merchant_name": "GrandPalace Hotels",
            "merchant_category": "Travel & Lodging",
            "description": (
                "Customer booked a 3-night stay at GrandPalace Hotel with a 'free cancellation "
                "up to 48 hours before check-in' policy. Customer cancelled 72 hours before "
                "check-in but was still charged the full $675.00. Hotel claims the reservation "
                "was non-refundable but customer has cancellation confirmation email."
            ),
            "confidence_score": None,
        },
        "evidence": None,
        "decision": None,
    },
]


def run_seed():
    db = SessionLocal()
    try:
        # Clear existing data (order matters for FK constraints)
        db.query(AuditLog).delete()
        db.query(Decision).delete()
        db.query(Evidence).delete()
        db.query(Dispute).delete()
        db.commit()
        print("Cleared existing data.")

        for i, seed in enumerate(SEED_DISPUTES, start=1):
            d_data = seed["dispute"]
            dispute = Dispute(**d_data)
            db.add(dispute)
            db.flush()  # get dispute.id

            # Evidence
            ev_data = seed.get("evidence")
            if ev_data:
                ev = Evidence(
                    dispute_id=dispute.id,
                    file_name=ev_data["file_name"],
                    file_type=ev_data["file_type"],
                    file_path=ev_data["file_path"],
                    parsed_text=ev_data.get("parsed_text"),
                    parsed_metadata=ev_data.get("parsed_metadata"),
                )
                db.add(ev)

            # Decision
            dec_data = seed.get("decision")
            if dec_data:
                dec = Decision(dispute_id=dispute.id, **dec_data)
                db.add(dec)

            # Audit log — always add creation entry
            db.add(AuditLog(
                dispute_id=dispute.id,
                action="DISPUTE_CREATED",
                performed_by="seed_script",
                details={"transaction_id": dispute.transaction_id, "amount": dispute.amount},
            ))

            if ev_data:
                db.add(AuditLog(
                    dispute_id=dispute.id,
                    action="EVIDENCE_UPLOADED",
                    performed_by="seed_script",
                    details={"file_name": ev_data["file_name"]},
                ))

            if dec_data:
                db.add(AuditLog(
                    dispute_id=dispute.id,
                    action="ANALYSIS_COMPLETED",
                    performed_by="seed_script",
                    details={
                        "outcome": dec_data["outcome"],
                        "recommended_action": dec_data["recommended_action"],
                        "confidence_score": dec_data["confidence_score"],
                    },
                ))

            db.commit()
            print(f"  [{i}/8] Seeded dispute {dispute.transaction_id} — {dispute.status}")

        print(f"\n✅ Seeded {len(SEED_DISPUTES)} disputes successfully.")

    except Exception as exc:
        db.rollback()
        print(f"❌ Seed failed: {exc}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
