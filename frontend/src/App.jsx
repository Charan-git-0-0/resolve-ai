import React, { useState, useEffect } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { Toaster } from 'react-hot-toast';
import toast from 'react-hot-toast';

import Header from './components/Header';
import StatsBanner from './components/StatsBanner';
import DisputeList from './components/DisputeList';
import DisputeDetail from './components/DisputeDetail';
import EvidencePanel from './components/EvidencePanel';
import AIDecisionCard from './components/AIDecisionCard';
import DisputeForm from './components/DisputeForm';
import MerchantPortal from './components/MerchantPortal';
import DisputeStatsChart from './components/DisputeStatsChart';

const MOCK_DISPUTE = {
  id: 1,
  transaction_id: 'TXN-908124',
  customer_id: 'CUST-1042',
  merchant_id: 'MERCH-8801',
  merchant_name: 'TechMart Electronics',
  amount: 249.99,
  dispute_reason: 'Item Not Received',
  status: 'RESOLVED',
  priority: 'HIGH',
  card_type: 'PLATINUM',
  description: 'Ordered wireless headphones on Aug 10. Item never arrived despite merchant claiming delivery.',
  created_at: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000).toISOString(),
  evidence_items: [
    {
      id: 101,
      submitted_by: 'CUSTOMER',
      evidence_type: 'RECEIPT',
      file_name: 'order_confirmation.pdf',
      raw_text: 'Order #908124 for Wireless Headphones - Amount: $249.99. Placed on Aug 10. Item never arrived.',
      parsed_metadata: {
        order_number: '#908124',
        amount: '$249.99',
        document_type_inferred: 'RECEIPT',
        confidence_score: 0.82,
      },
    },
    {
      id: 102,
      submitted_by: 'MERCHANT',
      evidence_type: 'SHIPPING_PROOF',
      file_name: 'fedex_delivery_proof.pdf',
      raw_text: 'FedEx Express Tracking 1Z9999999999999999 - Status: Delivered on Aug 14 to Front Door. Signed by Resident.',
      parsed_metadata: {
        tracking_number: '1Z9999999999999999',
        delivery_status: 'Delivered',
        merchant_name: 'TechMart',
        document_type_inferred: 'CARRIER_PROOF',
        confidence_score: 0.95,
      },
    },
  ],
  decision: {
    id: 501,
    winner: 'MERCHANT',
    confidence_score: 92.5,
    reasoning_summary:
      'Dispute resolved in favor of MERCHANT under AMEX Policy C401. The merchant provided valid carrier proof of delivery (Tracking ID: 1Z9999999999999999) confirming fulfillment on Aug 14. FedEx records show delivery to front door with resident signature. Customer claim of "Item Not Received" is directly refuted by verified carrier delivery logs. No evidence of fraud or carrier error was found.',
    policy_code_applied: 'C401',
    recommended_action: 'DENY_CLAIM',
    risk_flags: ['Tracking number format valid', 'Delivery signature present'],
    audit_trail: [
      {
        stage: '1. Classification Agent',
        status: 'COMPLETED',
        detail: "Classified transaction 'TXN-908124' ($249.99) as Sector: E-Commerce, Category: Item Not Received. Priority assigned: HIGH.",
        processing_time_ms: 142,
      },
      {
        stage: '2. Evidence Agent',
        status: 'COMPLETED',
        detail: 'Parsed 1 Customer document & 1 Merchant document. OCR confidence: 95%. Merchant delivery proof found: True. FedEx carrier log authenticated.',
        processing_time_ms: 387,
      },
      {
        stage: '3. Policy Reasoning Agent',
        status: 'COMPLETED',
        detail: 'Applied AMEX Chargeback Policy C401 (Goods/Services Not Provided). Policy similarity score: 0.94. Merchant fulfilled burden of proof.',
        processing_time_ms: 523,
      },
      {
        stage: '4. Resolution Agent',
        status: 'COMPLETED',
        detail: 'Final Decision: MERCHANT wins (Confidence: 92.5%). Recommended action: DENY_CLAIM. Transparent justification generated.',
        processing_time_ms: 201,
      },
    ],
  },
};

const pageVariants = {
  initial: { opacity: 0, y: 16 },
  animate: { opacity: 1, y: 0, transition: { duration: 0.35 } },
  exit: { opacity: 0, y: -10, transition: { duration: 0.2 } },
};

const toPct = (score) => {
  if (score == null) return 0;
  return score <= 1 ? Math.round(score * 1000) / 10 : Math.round(score * 10) / 10;
};

const normalizeDispute = (d) => {
  if (!d) return d;
  const rawEvidence = d.evidence_items || d.evidence || [];
  const evidence_items = rawEvidence.map((ev) => ({
    ...ev,
    submitted_by: ev.submitted_by || (ev.file_type === 'SHIPPING_PROOF' ? 'MERCHANT' : 'CUSTOMER'),
    evidence_type: ev.evidence_type || ev.file_type || 'RECEIPT',
    raw_text: ev.raw_text || ev.parsed_text || '',
  }));

  let decision = d.decision || null;
  if (decision) {
    const winner =
      decision.winner ||
      (decision.outcome === 'APPROVED' ? 'CUSTOMER' : decision.outcome === 'DENIED' ? 'MERCHANT' : 'PENDING');
    decision = {
      ...decision,
      winner,
      confidence_score: toPct(decision.confidence_score),
      reasoning_summary: decision.reasoning_summary || decision.reasoning || '',
      policy_code_applied:
        decision.policy_code_applied ||
        (Array.isArray(decision.policy_references) ? decision.policy_references[0] : 'C401'),
    };
  }

  return {
    ...d,
    dispute_reason: d.dispute_reason || d.reason || 'Dispute',
    evidence_items,
    decision,
  };
};

export default function App() {
  const [activeTab, setActiveTab] = useState('reviewer');
  const [disputes, setDisputes] = useState([]);
  const [selectedDisputeId, setSelectedDisputeId] = useState(1);
  const [evaluating, setEvaluating] = useState(false);
  const [resolvedToday, setResolvedToday] = useState(0);

  const fetchDisputes = async () => {
    try {
      const res = await fetch('/api/disputes');
      if (res.ok) {
        const raw = await res.json();
        const list = (Array.isArray(raw) ? raw : raw.items || []).map(normalizeDispute);
        setDisputes(list);
        if (list.length > 0 && !list.some((item) => item.id === selectedDisputeId)) {
          setSelectedDisputeId(list[0].id);
        }
      }
    } catch {
      // Backend not running — stay with mock data
    }
  };

  const fetchStats = async () => {
    try {
      const res = await fetch('/api/stats');
      if (res.ok) {
        const data = await res.json();
        setResolvedToday(data.resolved_count || 0);
      }
    } catch {
      setResolvedToday(31);
    }
  };

  useEffect(() => {
    fetchDisputes();
    fetchStats();
  }, []);

  const selectedDispute =
    disputes.find((d) => d.id === selectedDisputeId) || MOCK_DISPUTE;

  const handleRunAIEvaluation = async () => {
    setEvaluating(true);
    try {
      const res = await fetch(`/api/disputes/${selectedDispute.id}/evaluate`, {
        method: 'POST',
      });
      if (res.ok) {
        await fetchDisputes();
        toast.success('AI evaluation complete!');
      } else {
        toast.error('Evaluation failed — check backend logs.');
      }
    } catch {
      // Simulate evaluation with timeout in demo mode
      await new Promise((r) => setTimeout(r, 3200));
      toast.success('AI evaluation complete (Demo mode)');
    } finally {
      setEvaluating(false);
    }
  };

  const handleEvidenceUpload = async (files) => {
    try {
      for (const file of files) {
        const formData = new FormData();
        formData.append('file', file);
        await fetch(`/api/disputes/${selectedDispute.id}/evidence`, {
          method: 'POST',
          body: formData,
        });
      }
      toast.success(`${files.length} file(s) uploaded and parsed by OCR engine`);
      await fetchDisputes();
    } catch {
      toast.success(`${files.length} file(s) queued (Demo mode)`);
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100 flex flex-col">
      <Toaster
        position="top-right"
        toastOptions={{
          style: {
            background: '#0f172a',
            color: '#e2e8f0',
            border: '1px solid rgba(255,255,255,0.08)',
            borderRadius: '12px',
            fontSize: '13px',
          },
          success: { iconTheme: { primary: '#10b981', secondary: '#0f172a' } },
          error: { iconTheme: { primary: '#ef4444', secondary: '#0f172a' } },
        }}
      />

      <Header
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        resolvedToday={resolvedToday}
      />

      <main className="flex-1 max-w-screen-xl mx-auto w-full px-6 py-6 space-y-5">
        {/* Stats strip — always visible */}
        <StatsBanner />

        {/* Page content */}
        <AnimatePresence mode="wait">
          {activeTab === 'customer' && (
            <motion.div key="customer" {...pageVariants}>
              <DisputeForm onCreated={fetchDisputes} />
            </motion.div>
          )}

          {activeTab === 'merchant' && (
            <motion.div key="merchant" {...pageVariants}>
              <MerchantPortal
                disputes={disputes.length > 0 ? disputes : [MOCK_DISPUTE]}
                onUploadEvidence={fetchDisputes}
              />
            </motion.div>
          )}

          {activeTab === 'reviewer' && (
            <motion.div key="reviewer" {...pageVariants} className="space-y-5">
              {/* Charts row */}
              <DisputeStatsChart disputes={disputes.length > 0 ? disputes : [MOCK_DISPUTE]} />

              {/* Main workspace */}
              <div className="grid grid-cols-1 lg:grid-cols-4 gap-5">
                {/* Left: dispute list */}
                <div className="lg:col-span-1">
                  <DisputeList
                    disputes={disputes.length > 0 ? disputes : [MOCK_DISPUTE]}
                    selectedId={selectedDisputeId}
                    onSelect={setSelectedDisputeId}
                  />
                </div>

                {/* Right: case detail */}
                <div className="lg:col-span-3 space-y-5">
                  <DisputeDetail
                    dispute={selectedDispute}
                    onRunAI={handleRunAIEvaluation}
                    loading={evaluating}
                  />

                  {/* Evidence + AI side-by-side */}
                  <div className="grid grid-cols-1 xl:grid-cols-2 gap-5">
                    <EvidencePanel
                      evidence={selectedDispute.evidence_items || []}
                      onUpload={handleEvidenceUpload}
                    />
                    <AIDecisionCard
                      decision={selectedDispute.decision}
                      evaluating={evaluating}
                    />
                  </div>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </main>
    </div>
  );
}
