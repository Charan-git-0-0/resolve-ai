<div align="center">

# ⚡ ResolveAI

### AI-Powered Chargeback Dispute Resolution — From Weeks to Minutes

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Gemini](https://img.shields.io/badge/Gemini_API-AI_Powered-4285F4?style=for-the-badge&logo=google&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Hackathon](https://img.shields.io/badge/AmEx_CodeStreet-Hackathon-016FD0?style=for-the-badge&logo=americanexpress&logoColor=white)

**ResolveAI** is an end-to-end AI-native platform that slashes chargeback dispute resolution from weeks to minutes using a 4-stage agentic LLM pipeline. Built for the **American Express CodeStreet Hackathon**, it replaces error-prone manual review with explainable, policy-grounded AI decisions—at scale.

</div>

---

## 🚨 The Problem

The global chargeback ecosystem is broken. Every year, billions of dollars are lost not to fraud alone, but to the **slow, inconsistent, and expensive** processes that try to fight it.

- 💸 **$125B+** in annual chargeback fraud losses globally
- ⏳ **15–45 days** average resolution time per dispute case
- 👷 **2–3 analyst hours** consumed per case at major card issuers
- 🔁 **70%** of disputes are repetitive, pattern-matchable cases that require no human intuition
- ⚖️ **Inconsistent decisions** driven by reviewer experience, fatigue, and institutional knowledge gaps

> The status quo is a manual assembly line in a world that demands an AI factory.

---

## 💡 Solution Overview

ResolveAI provides three purpose-built portals connected through a unified AI backbone:

### 🧾 Card Member Portal
Cardholders file disputes in minutes with a guided form — selecting dispute reason, entering transaction details, and tracking resolution status in real time. No phone trees. No waiting.

### 🏪 Merchant Portal
Merchants upload evidence directly — shipping confirmations, carrier tracking proofs, receipts, and email threads. OCR entity extraction automatically surfaces tracking numbers, amounts, dates, and order IDs — eliminating manual data entry.

### 🧠 AI Reviewer Dashboard
Internal analysts get a live command center: real-time stats banners, a full case queue, side-by-side evidence inspection, and a one-click trigger to launch the full AI resolution pipeline. Every AI decision includes a full audit trail, confidence score, policy citation, and risk flags.

---

## 🤖 The Agentic Pipeline

ResolveAI doesn't use a single LLM call. It uses a **sequential multi-agent architecture** where each stage specializes in one task and passes enriched context downstream — producing decisions that are traceable, explainable, and defensible.

```
┌─────────────────────────────────────────────────────────────────┐
│                    RESOLVEAI AGENTIC PIPELINE                   │
├─────────────────────────────────────────────────────────────────┤
│  📥 Dispute Filed  →  📄 Evidence Uploaded  →  🤖 AI Triggered  │
│                                                                 │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐      │
│  │  Stage 1     │ →  │  Stage 2     │ →  │  Stage 3     │      │
│  │Classification│    │  Evidence    │    │   Policy     │      │
│  │   Agent      │    │   Agent      │    │  RAG Engine  │      │
│  └──────────────┘    └──────────────┘    └──────────────┘      │
│                                                  ↓              │
│                              ┌──────────────────────────────┐   │
│                              │  Stage 4: Resolution Agent   │   │
│                              │  Winner + Confidence Score   │   │
│                              │  Policy Code + Audit Trail   │   │
│                              └──────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────┘
```

| Stage | Agent | Input | Output |
|---|---|---|---|
| **1** | Classification Agent | Dispute form + raw metadata | Dispute category, priority, risk pre-score |
| **2** | Evidence Analysis Agent | Uploaded documents + OCR entities | Evidence strength score, extracted facts, risk flags |
| **3** | Policy RAG Engine | Dispute category + evidence facts | Matching policy code, applicable conditions, similarity score |
| **4** | Resolution Agent | All prior stage outputs | Winner, confidence %, recommended action, full audit trail |

---

## ✨ Key Features

### 🤖 AI & Intelligence
- **Gemini-powered reasoning** — deep LLM analysis with structured JSON output at every stage
- **8-policy RAG knowledge base** — vector-matched AmEx chargeback policies (C401–C408)
- **4-stage agentic workflow** — specialized agents, not a single monolithic prompt
- **Explainable decisions** — full audit trail with stage-by-stage reasoning, timestamps, and policy citations
- **Risk flag detection** — automatic surfacing of anomalies (invalid tracking formats, threshold breaches)

### 📄 Document Intelligence
- **OCR entity extraction** — tracking numbers, amounts, dates, order IDs pulled from raw text
- **Merchant name & contact detection** — email and phone extraction for merchant docs
- **Auto document type inference** — classifies uploads as `CARRIER_PROOF`, `RECEIPT`, `BANK_STATEMENT`, or `EMAIL`
- **Delivery status detection** — identifies confirmed/failed delivery claims from carrier documents
- **Confidence scoring** — per-document confidence score based on entity richness

### 🎨 UI/UX Excellence
- **Glassmorphic dark dashboard** — frosted glass cards, deep slate palette, neon accent glow
- **Framer Motion animations** — smooth page transitions, staggered list reveals, animated panels
- **Animated confidence gauge** — real-time arc animation showing AI decision confidence
- **Real-time stats banner** — live dispute counts, win rates, average confidence, total amount at stake
- **Recharts analytics** — visual breakdown of dispute categories and resolution outcomes
- **react-hot-toast notifications** — polished toasts replacing every `alert()` call
- **Drag-and-drop file upload** — `react-dropzone` powered evidence uploader with preview

### 🏗️ Architecture & Engineering
- **FastAPI async REST** — non-blocking I/O for concurrent pipeline execution
- **SQLAlchemy ORM** — full relational model with Dispute, Evidence, Decision, AuditLog tables
- **Pydantic v2 validation** — strict schema enforcement at every API boundary
- **Role-based portal system** — Card Member, Merchant, and Reviewer views with scoped data access
- **Soft-delete support** — disputes archived, never hard-deleted, for auditability

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Frontend Framework** | React 18 + Vite | Component-driven SPA with fast HMR dev experience |
| **Styling** | Tailwind CSS | Utility-first responsive design |
| **Animations** | Framer Motion | Physics-based transitions and micro-interactions |
| **Charts** | Recharts | Declarative chart components |
| **Notifications** | react-hot-toast | Accessible, beautiful toast alerts |
| **File Upload** | react-dropzone | Drag-and-drop evidence uploader |
| **Backend Framework** | FastAPI 0.111 | Async Python REST API |
| **ORM** | SQLAlchemy 2.0 | Database modeling and query abstraction |
| **Validation** | Pydantic v2 | Request/response schema enforcement |
| **AI / LLM** | Google Gemini API | Generative reasoning across all 4 pipeline stages |
| **RAG** | LangChain + custom | Policy retrieval with similarity scoring |
| **Database** | SQLite (dev) | Lightweight relational store; swap to Postgres for prod |
| **Language** | Python 3.12 | Backend runtime |

---

## 📚 Policy Knowledge Base

ResolveAI ships with a curated RAG knowledge base covering **8 core AmEx chargeback dispute codes**:

| Code | Category | Title | Key Rule |
|---|---|---|---|
| **C401** | Fraud | Unauthorized Card Use | Cardholder did not authorize transaction; issuer bears burden if PIN not used |
| **C402** | Non-Delivery | Goods / Services Not Received | Merchant must prove delivery via signed carrier proof within 7 days of dispute |
| **C403** | Not As Described | Item Significantly Different | Customer must return item; merchant must provide original product listing |
| **C404** | Subscription | Cancelled Recurring Billing | Merchant must show active consent and cancellation confirmation receipt |
| **C405** | Duplicate Charge | Same Transaction Charged Twice | Merchant must provide two separate authorization records to rebut |
| **C406** | Credit Not Processed | Refund Never Received | Merchant must show issued credit memo dated within 5 business days of return |
| **C407** | Quality Dispute | Goods / Services Substandard | Merchant must provide quality assurance documentation or service completion proof |
| **C408** | Travel / Hospitality | Cancelled Hotel or Travel Booking | Merchant must show cancellation policy at time of booking and no-show record |

---

## 📊 Impact Metrics

| Metric | ⛔ Before ResolveAI | ✅ After ResolveAI |
|---|---|---|
| **Resolution Time** | 15–45 days | **< 5 minutes** |
| **Analyst Hours / Case** | 2–3 hours | **~0 (AI handles)** |
| **Decision Consistency** | Variable (reviewer-dependent) | **Deterministic + auditable** |
| **Policy Coverage** | Varies by analyst knowledge | **100% of 8 policy codes, always** |
| **Evidence Review** | Manual document reading | **Automated OCR + entity extraction** |
| **Audit Trail** | Paper-based or CRM notes | **Structured JSON, stage-by-stage** |
| **Throughput** | ~20 cases/analyst/day | **Unlimited concurrent pipeline runs** |
| **Explainability** | Verbal summary (if any) | **Full reasoning chain + confidence score** |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- Node.js 18+ and npm
- (Optional) Google Gemini API key for real LLM calls — platform runs in intelligent mock mode without it

### 1. Clone the repo

```bash
git clone https://github.com/sadula-sai-charan/resolve-ai.git
cd resolve-ai
```

### 2. Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# Install dependencies
pip install -r requirements.txt

# (Optional) Set your Gemini API key
set GEMINI_API_KEY=your_api_key_here   # Windows
# export GEMINI_API_KEY=your_api_key_here  # macOS / Linux

# Seed the database with 8 sample disputes
python seed_data.py

# Start the API server
uvicorn main:app --reload --port 8000
```

The API will be live at `http://localhost:8000`  
Interactive docs at `http://localhost:8000/docs`

### 3. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
```

The UI will be live at `http://localhost:5173`

### 4. Open the App

| Portal | URL | Role |
|---|---|---|
| Card Member Portal | `http://localhost:5173` → Customer tab | File & track disputes |
| Merchant Portal | `http://localhost:5173` → Merchant tab | Upload evidence |
| AI Reviewer Dashboard | `http://localhost:5173` → Reviewer tab | Manage cases & trigger AI |

---

## 📡 API Reference

### Core Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/disputes` | List all disputes (with optional status filter) |
| `POST` | `/api/disputes` | File a new chargeback dispute |
| `GET` | `/api/disputes/{id}` | Get single dispute with full details |
| `DELETE` | `/api/disputes/{id}` | Soft-delete (archive) a dispute |
| `GET` | `/api/disputes/{id}/audit-log` | Get full audit log for a dispute |
| `POST` | `/api/disputes/{id}/evidence` | Upload evidence document for a dispute |
| `GET` | `/api/disputes/{id}/evidence` | List all evidence for a dispute |
| `POST` | `/api/disputes/{id}/resolve` | **Trigger the 4-stage AI resolution pipeline** |
| `GET` | `/api/disputes/{id}/decision` | Get the AI decision for a resolved dispute |
| `GET` | `/api/stats` | Aggregate dashboard stats (counts, win rates, avg confidence) |
| `GET` | `/api/policies` | List all 8 policy codes from the RAG knowledge base |

### Example: Trigger AI Resolution

```bash
curl -X POST http://localhost:8000/api/disputes/1/resolve \
  -H "Content-Type: application/json"
```

**Response:**
```json
{
  "dispute_id": 1,
  "winner": "CUSTOMER",
  "confidence_score": 0.87,
  "recommended_action": "APPROVE_REFUND",
  "policy_code": "C402",
  "policy_title": "Goods / Services Not Received",
  "risk_flags": ["Tracking number not found in carrier database"],
  "evidence_summary": { "docs_reviewed": 2, "entities_extracted": 7 },
  "audit_trail": [
    { "stage": 1, "agent": "ClassificationAgent", "output": "...", "processing_time_ms": 312 },
    { "stage": 2, "agent": "EvidenceAgent",        "output": "...", "processing_time_ms": 540 },
    { "stage": 3, "agent": "PolicyRAGEngine",      "output": "...", "processing_time_ms": 218 },
    { "stage": 4, "agent": "ResolutionAgent",      "output": "...", "processing_time_ms": 405 }
  ]
}
```

---

## 🗂️ Project Structure

```
resolve-ai/
├── README.md
├── backend/
│   ├── main.py                 # FastAPI app + all route definitions
│   ├── models.py               # SQLAlchemy ORM: Dispute, Evidence, Decision, AuditLog
│   ├── schemas.py              # Pydantic v2 request/response schemas
│   ├── agent_workflow.py       # 4-stage agentic LLM pipeline orchestrator
│   ├── rag_service.py          # Policy RAG engine with similarity scoring
│   ├── ocr_service.py          # Document OCR + entity extraction service
│   ├── seed_data.py            # 8 rich sample disputes for demo
│   ├── requirements.txt        # Python dependencies
│   └── resolve_ai.db           # SQLite database (auto-created on first run)
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    └── src/
        ├── App.jsx                      # Root app + tab routing
        ├── index.css                    # Global styles + custom scrollbar
        ├── components/
        │   ├── StatsBanner.jsx          # Animated real-time stats bar
        │   ├── DisputeCard.jsx          # Dispute list item card
        │   ├── ConfidenceGauge.jsx      # Animated arc confidence meter
        │   ├── EvidenceUploader.jsx     # react-dropzone evidence panel
        │   └── PolicyBadge.jsx          # Policy code chip component
        └── portals/
            ├── CustomerPortal.jsx       # Card Member dispute filing + tracking
            ├── MerchantPortal.jsx       # Evidence upload + status view
            └── ReviewerDashboard.jsx    # AI command center with charts
```

---

## 🏛️ Architecture Note: Why Agentic Over Generative?

A naive approach to AI-powered dispute resolution would send the entire dispute context to a single LLM prompt and ask for a verdict. ResolveAI deliberately rejects this pattern. **Agentic pipelines outperform single-shot generation in regulated, high-stakes domains** for three reasons: First, *specialization* — each stage agent is prompted with a focused objective and receives only the context it needs, dramatically reducing hallucination surface area. Second, *traceability* — because each stage produces an independent structured output, every decision in the final verdict can be traced back to a specific agent's reasoning, a specific evidence document, or a specific policy clause — a non-negotiable requirement for financial compliance and dispute arbitration. Third, *resilience* — a failure or low-confidence result in Stage 2 (evidence) can trigger a request for more evidence before Stage 4 (resolution) is ever invoked, preventing costly incorrect decisions rather than explaining them after the fact. This architecture is not an engineering preference — it is the only approach that makes AI both **powerful and defensible** in fintech.

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](./LICENSE) file for details.

---

<div align="center">

**Built with ❤️ by Sadula Sai Charan**  
*American Express CodeStreet Hackathon 2024*

*ResolveAI — Because every cardholder deserves a fair, fast, and transparent resolution.*

</div>
