import React from 'react';
import { motion } from 'framer-motion';
import { CheckCircle2, Loader2, Clock } from 'lucide-react';

const STAGE_COLORS = {
  COMPLETED: {
    circle: 'bg-emerald-500 border-emerald-400',
    text: 'text-emerald-400',
    icon: CheckCircle2,
  },
  IN_PROGRESS: {
    circle: 'bg-amber-500/20 border-amber-500',
    text: 'text-amber-400',
    icon: Loader2,
  },
  PENDING: {
    circle: 'bg-slate-800 border-slate-700',
    text: 'text-slate-500',
    icon: Clock,
  },
};

export default function AuditTrail({ stages = [] }) {
  if (!stages || stages.length === 0) return null;

  return (
    <div className="space-y-1">
      <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-widest mb-3">
        Agentic Pipeline Audit Trail
      </h4>
      <div className="relative">
        {/* Vertical connecting line */}
        <div className="absolute left-4 top-4 bottom-4 w-px bg-slate-800" />

        <div className="space-y-3">
          {stages.map((stage, idx) => {
            const status = stage.status || 'COMPLETED';
            const cfg = STAGE_COLORS[status] || STAGE_COLORS.PENDING;
            const Icon = cfg.icon;

            return (
              <motion.div
                key={idx}
                initial={{ opacity: 0, x: -16 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: idx * 0.12, duration: 0.4 }}
                className="flex items-start gap-4 pl-0"
              >
                {/* Stage number circle */}
                <div
                  className={`relative z-10 flex-shrink-0 w-8 h-8 rounded-full border-2 ${cfg.circle} flex items-center justify-center`}
                >
                  <span className="text-[10px] font-black text-white">{idx + 1}</span>
                </div>

                {/* Content */}
                <div className="flex-1 bg-slate-900/60 border border-white/5 rounded-xl p-3 min-w-0">
                  <div className="flex items-center justify-between mb-1 flex-wrap gap-1">
                    <span className={`text-xs font-bold ${cfg.text}`}>
                      {stage.stage || `Stage ${idx + 1}`}
                    </span>
                    <div className="flex items-center gap-2">
                      {stage.processing_time_ms !== undefined && (
                        <span className="text-[10px] text-slate-500 font-mono">
                          {stage.processing_time_ms}ms
                        </span>
                      )}
                      <span
                        className={`text-[10px] font-semibold px-1.5 py-0.5 rounded ${
                          status === 'COMPLETED'
                            ? 'bg-emerald-500/15 text-emerald-400'
                            : status === 'IN_PROGRESS'
                            ? 'bg-amber-500/15 text-amber-400'
                            : 'bg-slate-800 text-slate-500'
                        }`}
                      >
                        {status}
                      </span>
                    </div>
                  </div>
                  <p className="text-[11px] text-slate-400 leading-relaxed">{stage.detail}</p>
                </div>
              </motion.div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
