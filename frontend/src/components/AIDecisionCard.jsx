import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Scale, Zap, AlertTriangle, CheckCircle2, Cpu, ScanLine } from 'lucide-react';
import ConfidenceGauge from './ConfidenceGauge';
import PolicyBadge from './PolicyBadge';
import AuditTrail from './AuditTrail';

const PROCESSING_STAGES = [
  'Classifying transaction type...',
  'Parsing evidence documents...',
  'Querying policy knowledge base...',
  'Running resolution agent...',
];

function ReadyState() {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="flex flex-col items-center justify-center py-12 gap-4"
    >
      {/* Animated scanning lines */}
      <div className="relative w-24 h-24">
        <div className="w-24 h-24 rounded-full border-2 border-slate-700 flex items-center justify-center">
          <div className="w-16 h-16 rounded-full border border-slate-600 flex items-center justify-center">
            <Scale className="h-8 w-8 text-slate-500" />
          </div>
        </div>
        {/* Orbiting dot */}
        <motion.div
          className="absolute top-0 left-1/2 w-2.5 h-2.5 rounded-full bg-blue-500 shadow-lg shadow-blue-500/50"
          style={{ marginLeft: '-5px', marginTop: '-5px', originX: '5px', originY: '53px' }}
          animate={{ rotate: 360 }}
          transition={{ duration: 2.5, repeat: Infinity, ease: 'linear' }}
        />
      </div>
      <div className="text-center">
        <p className="text-sm font-semibold text-slate-300">Ready to Analyze</p>
        <p className="text-xs text-slate-500 mt-1">Click "Run AI Pipeline" to evaluate this dispute</p>
      </div>
      {/* Scanning lines effect */}
      <div className="w-full max-w-sm space-y-1.5 opacity-30">
        {[...Array(4)].map((_, i) => (
          <motion.div
            key={i}
            className="h-1.5 bg-slate-700 rounded-full shimmer"
            animate={{ opacity: [0.3, 0.7, 0.3] }}
            transition={{ duration: 1.8, delay: i * 0.3, repeat: Infinity }}
            style={{ width: `${60 + Math.random() * 40}%` }}
          />
        ))}
      </div>
    </motion.div>
  );
}

function ProcessingState() {
  const [stageIdx, setStageIdx] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setStageIdx((prev) => (prev + 1) % PROCESSING_STAGES.length);
    }, 900);
    return () => clearInterval(interval);
  }, []);

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      className="flex flex-col items-center justify-center py-10 gap-5"
    >
      {/* Pulsing AI orb */}
      <div className="relative w-20 h-20 flex items-center justify-center">
        <motion.div
          className="absolute inset-0 rounded-full bg-violet-500/20"
          animate={{ scale: [1, 1.4, 1] }}
          transition={{ duration: 1.5, repeat: Infinity }}
        />
        <motion.div
          className="absolute inset-2 rounded-full bg-violet-500/30"
          animate={{ scale: [1, 1.2, 1] }}
          transition={{ duration: 1.5, repeat: Infinity, delay: 0.2 }}
        />
        <div className="relative w-12 h-12 rounded-full bg-violet-600 flex items-center justify-center pulse-glow-violet">
          <Cpu className="h-6 w-6 text-white" />
        </div>
      </div>

      <div className="text-center space-y-2">
        <p className="text-sm font-bold text-violet-300">AI Pipeline Running</p>
        <AnimatePresence mode="wait">
          <motion.p
            key={stageIdx}
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -6 }}
            className="text-xs text-slate-400"
          >
            {PROCESSING_STAGES[stageIdx]}
          </motion.p>
        </AnimatePresence>
      </div>

      {/* Progress shimmer bar */}
      <div className="w-full max-w-xs h-1.5 bg-slate-800 rounded-full overflow-hidden">
        <motion.div
          className="h-full bg-gradient-to-r from-violet-500 to-blue-500 rounded-full"
          animate={{ x: ['-100%', '200%'] }}
          transition={{ duration: 1.5, repeat: Infinity, ease: 'easeInOut' }}
          style={{ width: '50%' }}
        />
      </div>
    </motion.div>
  );
}

function DecisionState({ decision }) {
  const isCustomer = decision.winner === 'CUSTOMER';
  const winnerColor = isCustomer
    ? { bg: 'from-blue-900/40 to-blue-950/60', border: 'border-blue-500/40', badge: 'bg-blue-500/20 text-blue-300 border-blue-500/40', glow: 'shadow-blue-500/20' }
    : { bg: 'from-emerald-900/30 to-emerald-950/60', border: 'border-emerald-500/40', badge: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40', glow: 'shadow-emerald-500/20' };

  const actionColorMap = {
    APPROVE_REFUND: 'bg-emerald-500/20 text-emerald-300 border-emerald-500/30',
    DENY_CLAIM: 'bg-red-500/20 text-red-300 border-red-500/30',
    REQUEST_MORE_EVIDENCE: 'bg-amber-500/20 text-amber-300 border-amber-500/30',
  };
  const actionColor = actionColorMap[decision.recommended_action] || 'bg-slate-800 text-slate-300 border-slate-700';

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.97 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.5 }}
      className="space-y-5"
    >
      {/* Winner banner */}
      <div className={`bg-gradient-to-r ${winnerColor.bg} border ${winnerColor.border} rounded-2xl p-5 shadow-xl ${winnerColor.glow} flex items-center justify-between`}>
        <div>
          <p className="text-xs text-slate-400 uppercase tracking-widest mb-1 font-semibold">Verdict</p>
          <motion.div
            initial={{ scale: 0.8, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ delay: 0.2, type: 'spring', stiffness: 300 }}
            className={`text-3xl font-black tracking-tight border ${winnerColor.badge} px-4 py-1.5 rounded-xl inline-block`}
          >
            {decision.winner}
          </motion.div>
          <p className="text-xs text-slate-400 mt-2">wins this dispute</p>
        </div>
        <ConfidenceGauge score={decision.confidence_score || 0} />
      </div>

      {/* Policy + Recommended Action */}
      <div className="flex items-center gap-3 flex-wrap">
        <div>
          <p className="text-[10px] text-slate-500 mb-1 uppercase tracking-wide">Policy Applied</p>
          <PolicyBadge code={decision.policy_code_applied} />
        </div>
        {decision.recommended_action && (
          <div>
            <p className="text-[10px] text-slate-500 mb-1 uppercase tracking-wide">Recommended Action</p>
            <span className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full border text-xs font-bold tracking-wide ${actionColor}`}>
              <CheckCircle2 className="h-3 w-3" />
              {decision.recommended_action.replace(/_/g, ' ')}
            </span>
          </div>
        )}
      </div>

      {/* Reasoning */}
      <div>
        <p className="text-[10px] text-slate-500 uppercase tracking-widest mb-2 font-semibold">AI Reasoning</p>
        <div className="bg-slate-900/80 border border-white/5 rounded-xl p-4">
          <p className="text-xs text-slate-300 leading-relaxed">{decision.reasoning_summary}</p>
        </div>
      </div>

      {/* Risk flags */}
      {decision.risk_flags && decision.risk_flags.length > 0 && (
        <div>
          <p className="text-[10px] text-slate-500 uppercase tracking-widest mb-2 font-semibold flex items-center gap-1.5">
            <AlertTriangle className="h-3 w-3 text-amber-400" />
            Risk Flags
          </p>
          <div className="flex flex-wrap gap-2">
            {decision.risk_flags.map((flag, i) => (
              <span
                key={i}
                className="text-xs px-2.5 py-1 rounded-full bg-amber-500/15 border border-amber-500/30 text-amber-300 font-medium"
              >
                ⚠ {flag}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Audit trail */}
      {decision.audit_trail && decision.audit_trail.length > 0 && (
        <AuditTrail stages={decision.audit_trail} />
      )}
    </motion.div>
  );
}

export default function AIDecisionCard({ decision, evaluating }) {
  return (
    <div className="bg-gradient-to-br from-slate-950 via-slate-950 to-violet-950/20 border border-violet-500/20 rounded-2xl p-6 shadow-2xl">
      <div className="flex items-center gap-2 mb-5 border-b border-white/5 pb-4">
        <div className="p-1.5 bg-violet-500/20 rounded-lg">
          <Zap className="h-4 w-4 text-violet-400" />
        </div>
        <h3 className="text-sm font-bold text-white">AI Decision Engine</h3>
        <span className="ml-auto text-[10px] text-violet-400 bg-violet-500/10 border border-violet-500/20 px-2 py-0.5 rounded-full font-semibold tracking-wide">
          AMEX POLICY ENGINE v2
        </span>
      </div>

      <AnimatePresence mode="wait">
        {evaluating ? (
          <ProcessingState key="processing" />
        ) : decision ? (
          <DecisionState key="decision" decision={decision} />
        ) : (
          <ReadyState key="ready" />
        )}
      </AnimatePresence>
    </div>
  );
}
