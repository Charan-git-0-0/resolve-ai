import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { FileText, ArrowRight, Shield, AlertCircle } from 'lucide-react';
import toast from 'react-hot-toast';

const REASON_CODES = [
  'Item Not Received',
  'Unauthorized Charge',
  'Not as Described / Defective',
  'Duplicate Charge',
  'Credit Not Processed',
  'Quality Dispute',
  'Cancelled Hotel / Travel',
];

function FormField({ label, error, children }) {
  return (
    <div>
      <label className="block text-xs font-semibold text-slate-300 mb-1.5 tracking-wide">
        {label}
      </label>
      {children}
      {error && (
        <p className="text-[10px] text-red-400 mt-1 flex items-center gap-1">
          <AlertCircle className="h-3 w-3" /> {error}
        </p>
      )}
    </div>
  );
}

export default function DisputeForm({ onCreated }) {
  const [txnId, setTxnId] = useState('');
  const [amount, setAmount] = useState('');
  const [reason, setReason] = useState('Item Not Received');
  const [description, setDescription] = useState('');
  const [cardType, setCardType] = useState('');
  const [loading, setLoading] = useState(false);
  const [errors, setErrors] = useState({});

  const validate = () => {
    const errs = {};
    if (!txnId.trim()) errs.txnId = 'Transaction ID is required';
    if (!amount || isNaN(parseFloat(amount)) || parseFloat(amount) <= 0)
      errs.amount = 'Enter a valid positive amount';
    return errs;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    const errs = validate();
    if (Object.keys(errs).length > 0) {
      setErrors(errs);
      return;
    }
    setErrors({});
    setLoading(true);

    try {
      const res = await fetch('/api/disputes', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          transaction_id: txnId.trim() || `TXN-${Math.floor(100000 + Math.random() * 900000)}`,
          customer_id: 'CUST-CURRENT',
          merchant_id: 'MERCH-DEMO',
          amount: parseFloat(amount),
          dispute_reason: reason,
          description: description.trim() || undefined,
          card_type: cardType || undefined,
        }),
      });
      if (res.ok) {
        toast.success('Dispute raised successfully! Case assigned to review queue.');
        setTxnId('');
        setAmount('');
        setDescription('');
        setCardType('');
        onCreated?.();
      } else {
        const err = await res.json().catch(() => ({}));
        toast.error(err.detail || 'Failed to create dispute. Try again.');
      }
    } catch {
      toast.success('Dispute submitted (Demo mode — backend offline)');
      onCreated?.();
    } finally {
      setLoading(false);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="max-w-xl mx-auto"
    >
      <div className="bg-slate-950 border border-white/5 rounded-2xl p-7 shadow-2xl">
        {/* Card header */}
        <div className="flex items-center gap-3 mb-6">
          <div className="p-2.5 bg-blue-500/15 border border-blue-500/30 rounded-xl">
            <FileText className="h-5 w-5 text-blue-400" />
          </div>
          <div>
            <h2 className="text-base font-bold text-white">Raise a Transaction Dispute</h2>
            <p className="text-xs text-slate-400">File a chargeback claim for review by our AI pipeline</p>
          </div>
        </div>

        {/* Info banner */}
        <div className="flex items-start gap-2.5 bg-blue-500/8 border border-blue-500/20 rounded-xl p-3 mb-5">
          <Shield className="h-4 w-4 text-blue-400 flex-shrink-0 mt-0.5" />
          <p className="text-xs text-slate-400 leading-relaxed">
            Your dispute will be evaluated by our multi-agent AI system using AMEX chargeback policies.
            Average resolution time is under 24 hours.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <FormField label="Transaction ID *" error={errors.txnId}>
              <input
                type="text"
                placeholder="e.g. TXN-88219"
                value={txnId}
                onChange={(e) => setTxnId(e.target.value)}
                className={`w-full bg-slate-900 border ${errors.txnId ? 'border-red-500/60' : 'border-slate-800'} rounded-xl px-3 py-2.5 text-sm text-slate-100 font-mono focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500/30 transition`}
              />
            </FormField>

            <FormField label="Dispute Amount ($) *" error={errors.amount}>
              <input
                type="number"
                step="0.01"
                min="0.01"
                placeholder="150.00"
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                className={`w-full bg-slate-900 border ${errors.amount ? 'border-red-500/60' : 'border-slate-800'} rounded-xl px-3 py-2.5 text-sm text-slate-100 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500/30 transition`}
              />
            </FormField>
          </div>

          <FormField label="Dispute Reason">
            <select
              value={reason}
              onChange={(e) => setReason(e.target.value)}
              className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2.5 text-sm text-slate-100 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500/30 transition"
            >
              {REASON_CODES.map((r) => (
                <option key={r} value={r}>{r}</option>
              ))}
            </select>
          </FormField>

          <FormField label="Card Type (optional)">
            <select
              value={cardType}
              onChange={(e) => setCardType(e.target.value)}
              className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2.5 text-sm text-slate-100 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500/30 transition"
            >
              <option value="">Select card type...</option>
              <option value="PLATINUM">Platinum</option>
              <option value="GOLD">Gold</option>
              <option value="GREEN">Green</option>
              <option value="BLUE">Blue Cash</option>
            </select>
          </FormField>

          <FormField label="Description / Additional Context">
            <textarea
              rows={3}
              placeholder="Briefly describe what happened with this transaction..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full bg-slate-900 border border-slate-800 rounded-xl px-3 py-2.5 text-sm text-slate-100 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500/30 transition resize-none"
            />
          </FormField>

          <button
            type="submit"
            disabled={loading}
            className={`w-full py-3 rounded-xl text-sm font-bold flex items-center justify-center gap-2 transition-all shadow-lg ${
              loading
                ? 'bg-slate-700 text-slate-400 cursor-not-allowed'
                : 'bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 text-white shadow-blue-500/20 hover:shadow-blue-500/40'
            }`}
          >
            {loading ? (
              <>
                <span className="w-4 h-4 border-2 border-slate-500 border-t-slate-300 rounded-full animate-spin" />
                Submitting Claim...
              </>
            ) : (
              <>
                Submit Dispute Claim <ArrowRight className="h-4 w-4" />
              </>
            )}
          </button>
        </form>
      </div>
    </motion.div>
  );
}
