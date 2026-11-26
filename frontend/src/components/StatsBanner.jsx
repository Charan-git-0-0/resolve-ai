import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { FileText, CheckCircle2, Clock, TrendingUp, DollarSign } from 'lucide-react';

function useCountUp(target, duration = 1500) {
  const [value, setValue] = useState(0);
  useEffect(() => {
    if (!target) return;
    const start = performance.now();
    const animate = (now) => {
      const elapsed = now - start;
      const progress = Math.min(elapsed / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      setValue(parseFloat((eased * target).toFixed(1)));
      if (progress < 1) requestAnimationFrame(animate);
    };
    requestAnimationFrame(animate);
  }, [target, duration]);
  return value;
}

function StatCard({ icon: Icon, label, value, suffix = '', prefix = '', color, delay = 0 }) {
  const colorMap = {
    blue: {
      bg: 'bg-blue-500/10',
      border: 'border-blue-500/20',
      icon: 'text-blue-400',
      value: 'text-blue-300',
      glow: 'shadow-blue-500/10',
    },
    emerald: {
      bg: 'bg-emerald-500/10',
      border: 'border-emerald-500/20',
      icon: 'text-emerald-400',
      value: 'text-emerald-300',
      glow: 'shadow-emerald-500/10',
    },
    violet: {
      bg: 'bg-violet-500/10',
      border: 'border-violet-500/20',
      icon: 'text-violet-400',
      value: 'text-violet-300',
      glow: 'shadow-violet-500/10',
    },
    amber: {
      bg: 'bg-amber-500/10',
      border: 'border-amber-500/20',
      icon: 'text-amber-400',
      value: 'text-amber-300',
      glow: 'shadow-amber-500/10',
    },
  };
  const c = colorMap[color] || colorMap.blue;
  const animated = useCountUp(value);

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay, duration: 0.5 }}
      className={`flex-1 min-w-0 ${c.bg} border ${c.border} rounded-2xl px-5 py-4 shadow-lg ${c.glow} flex items-center gap-4`}
    >
      <div className={`p-2.5 rounded-xl ${c.bg} border ${c.border}`}>
        <Icon className={`h-5 w-5 ${c.icon}`} />
      </div>
      <div>
        <p className="text-xs text-slate-400 font-medium">{label}</p>
        <p className={`text-2xl font-black tracking-tight ${c.value}`}>
          {prefix}{typeof value === 'number' && value % 1 !== 0 ? animated.toFixed(1) : Math.floor(animated)}{suffix}
        </p>
      </div>
    </motion.div>
  );
}

export default function StatsBanner() {
  const [stats, setStats] = useState({
    total_disputes: 0,
    resolved_count: 0,
    avg_confidence_score: 0,
    total_amount_disputed: 0,
  });

  useEffect(() => {
    fetch('/api/stats')
      .then((r) => r.json())
      .then((data) => {
        const avg = data.avg_confidence_score ?? 0;
        setStats({
          ...data,
          avg_confidence_score: avg <= 1 ? Math.round(avg * 1000) / 10 : Math.round(avg * 10) / 10,
        });
      })
      .catch(() => {
        // Fallback demo data
        setStats({
          total_disputes: 42,
          resolved_count: 31,
          avg_confidence_score: 87.4,
          total_amount_disputed: 18420.5,
        });
      });
  }, []);

  return (
    <div className="flex gap-3 w-full">
      <StatCard
        icon={FileText}
        label="Total Disputes"
        value={stats.total_disputes}
        color="blue"
        delay={0}
      />
      <StatCard
        icon={CheckCircle2}
        label="Resolved"
        value={stats.resolved_count}
        color="emerald"
        delay={0.1}
      />
      <StatCard
        icon={TrendingUp}
        label="Avg Confidence"
        value={stats.avg_confidence_score}
        suffix="%"
        color="violet"
        delay={0.2}
      />
      <StatCard
        icon={DollarSign}
        label="Total Disputed"
        value={stats.total_amount_disputed}
        prefix="$"
        color="amber"
        delay={0.3}
      />
    </div>
  );
}
