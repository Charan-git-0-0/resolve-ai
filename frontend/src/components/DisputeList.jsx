import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { FileText, AlertCircle, Clock, CheckCircle2, XCircle } from 'lucide-react';

function StatusBadge({ status }) {
  const map = {
    PENDING: { label: 'Pending', cls: 'bg-amber-500/15 text-amber-400 border-amber-500/30' },
    UNDER_REVIEW: { label: 'Under Review', cls: 'bg-blue-500/15 text-blue-400 border-blue-500/30' },
    RESOLVED: { label: 'Resolved', cls: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30' },
    ARCHIVED: { label: 'Archived', cls: 'bg-slate-500/15 text-slate-400 border-slate-500/30' },
  };
  const cfg = map[status] || { label: status, cls: 'bg-slate-800 text-slate-300 border-slate-700' };
  return (
    <span className={`text-[10px] font-bold tracking-wide px-2 py-0.5 rounded-full border ${cfg.cls}`}>
      {cfg.label}
    </span>
  );
}

function StatusIcon({ status }) {
  if (status === 'RESOLVED') return <CheckCircle2 className="h-3 w-3 text-emerald-400" />;
  if (status === 'UNDER_REVIEW') return <Clock className="h-3 w-3 text-blue-400" />;
  if (status === 'PENDING') return <AlertCircle className="h-3 w-3 text-amber-400" />;
  return <XCircle className="h-3 w-3 text-slate-400" />;
}

export default function DisputeList({ disputes, selectedId, onSelect }) {
  const displayDisputes = disputes.length > 0 ? disputes : [
    {
      id: 1,
      transaction_id: 'TXN-908124',
      amount: 249.99,
      dispute_reason: 'Item Not Received',
      status: 'RESOLVED',
      created_at: new Date().toISOString(),
      merchant_name: 'TechMart',
    },
  ];

  return (
    <div className="bg-slate-950 border border-white/5 rounded-2xl p-4 shadow-2xl flex flex-col gap-3">
      <div className="flex items-center justify-between mb-1">
        <h3 className="text-sm font-semibold text-slate-300 flex items-center gap-2">
          <FileText className="h-4 w-4 text-blue-400" />
          Active Cases
        </h3>
        <span className="text-xs bg-slate-800 text-slate-400 px-2 py-0.5 rounded-full border border-slate-700">
          {displayDisputes.length}
        </span>
      </div>

      <div className="space-y-2 overflow-y-auto max-h-[calc(100vh-280px)] pr-0.5">
        <AnimatePresence>
          {displayDisputes.map((d, i) => {
            const isSelected = selectedId === d.id;
            return (
              <motion.div
                key={d.id}
                initial={{ opacity: 0, x: -12 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.05 }}
                onClick={() => onSelect(d.id)}
                className={`p-3 rounded-xl border cursor-pointer transition-all duration-200 ${
                  isSelected
                    ? 'bg-blue-600/10 border-blue-500/40 shadow-lg shadow-blue-500/5'
                    : 'bg-slate-900/60 border-white/5 hover:border-slate-600 hover:bg-slate-900'
                }`}
              >
                <div className="flex justify-between items-start mb-1.5">
                  <span className="font-mono text-xs font-semibold text-slate-200 tracking-tight">
                    {d.transaction_id}
                  </span>
                  <span className="text-xs font-bold text-emerald-400">${parseFloat(d.amount).toFixed(2)}</span>
                </div>
                <p className="text-[11px] text-slate-400 mb-2 leading-snug">{d.dispute_reason}</p>
                <div className="flex items-center justify-between">
                  <StatusBadge status={d.status} />
                  <div className="flex items-center gap-1">
                    <StatusIcon status={d.status} />
                    <span className="text-[10px] text-slate-500">
                      {new Date(d.created_at || Date.now()).toLocaleDateString('en-US', {
                        month: 'short', day: 'numeric',
                      })}
                    </span>
                  </div>
                </div>
                {d.merchant_name && (
                  <p className="text-[10px] text-slate-500 mt-1 truncate">📦 {d.merchant_name}</p>
                )}
              </motion.div>
            );
          })}
        </AnimatePresence>
      </div>
    </div>
  );
}
