import React from 'react';
import { motion } from 'framer-motion';
import { Hash, DollarSign, User, Store, Calendar, Tag, Sparkles } from 'lucide-react';

function InfoRow({ icon: Icon, label, value, mono = false }) {
  return (
    <div className="flex items-center gap-3">
      <div className="p-1.5 bg-slate-800 rounded-lg">
        <Icon className="h-3.5 w-3.5 text-slate-400" />
      </div>
      <div>
        <p className="text-[10px] text-slate-500 leading-none">{label}</p>
        <p className={`text-xs text-slate-200 font-medium ${mono ? 'font-mono tracking-tight' : ''}`}>{value}</p>
      </div>
    </div>
  );
}

export default function DisputeDetail({ dispute, onRunAI, loading }) {
  if (!dispute) return null;

  const statusColorMap = {
    PENDING: 'text-amber-400 bg-amber-500/10 border-amber-500/30',
    UNDER_REVIEW: 'text-blue-400 bg-blue-500/10 border-blue-500/30',
    RESOLVED: 'text-emerald-400 bg-emerald-500/10 border-emerald-500/30',
    ARCHIVED: 'text-slate-400 bg-slate-800 border-slate-700',
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.35 }}
      className="bg-slate-950 border border-white/5 rounded-2xl p-6 shadow-2xl"
    >
      {/* Header row */}
      <div className="flex items-start justify-between mb-5">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <h2 className="text-xl font-black text-white font-mono tracking-tight">
              {dispute.transaction_id}
            </h2>
            <span className="text-xs bg-slate-800 text-slate-400 px-2.5 py-0.5 rounded-full border border-slate-700 font-mono">
              #{dispute.id}
            </span>
            <span className={`text-xs px-2.5 py-0.5 rounded-full border font-semibold ${statusColorMap[dispute.status] || statusColorMap.PENDING}`}>
              {dispute.status}
            </span>
          </div>
          <p className="text-sm text-slate-400">{dispute.dispute_reason}</p>
          {dispute.description && (
            <p className="text-xs text-slate-500 mt-1 max-w-xl">{dispute.description}</p>
          )}
        </div>

        <button
          onClick={onRunAI}
          disabled={loading}
          className={`flex items-center gap-2 px-4 py-2.5 rounded-xl text-sm font-semibold transition-all shadow-lg ${
            loading
              ? 'bg-slate-700 text-slate-400 cursor-not-allowed'
              : 'bg-gradient-to-r from-violet-600 to-blue-600 hover:from-violet-500 hover:to-blue-500 text-white shadow-violet-500/20 hover:shadow-violet-500/40'
          }`}
        >
          <Sparkles className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
          {loading ? 'Analyzing...' : 'Run AI Pipeline'}
        </button>
      </div>

      {/* Detail grid */}
      <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
        <InfoRow icon={DollarSign} label="Amount Disputed" value={`$${parseFloat(dispute.amount).toFixed(2)}`} />
        <InfoRow icon={User} label="Customer ID" value={dispute.customer_id} mono />
        <InfoRow icon={Store} label="Merchant ID" value={dispute.merchant_id} mono />
        {dispute.merchant_name && (
          <InfoRow icon={Store} label="Merchant Name" value={dispute.merchant_name} />
        )}
        {dispute.card_type && (
          <InfoRow icon={Tag} label="Card Type" value={dispute.card_type} />
        )}
        <InfoRow
          icon={Calendar}
          label="Filed On"
          value={new Date(dispute.created_at || Date.now()).toLocaleDateString('en-US', {
            year: 'numeric', month: 'short', day: 'numeric',
          })}
        />
        {dispute.priority && (
          <InfoRow icon={Hash} label="Priority" value={dispute.priority} />
        )}
      </div>
    </motion.div>
  );
}
