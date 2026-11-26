import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ShieldCheck, UserCheck, Store, BrainCircuit, CheckCircle, TrendingUp } from 'lucide-react';

const NAV_TABS = [
  { id: 'customer', label: 'Card Member', icon: UserCheck, color: 'blue' },
  { id: 'merchant', label: 'Merchant', icon: Store, color: 'emerald' },
  { id: 'reviewer', label: 'AI Reviewer', icon: BrainCircuit, color: 'violet' },
];

function AnimatedCounter({ target, duration = 1500, suffix = '' }) {
  const [value, setValue] = useState(0);
  const startRef = useRef(null);

  useEffect(() => {
    if (target === 0) return;
    const start = performance.now();
    const animate = (now) => {
      const elapsed = now - start;
      const progress = Math.min(elapsed / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      setValue(Math.floor(eased * target));
      if (progress < 1) requestAnimationFrame(animate);
    };
    requestAnimationFrame(animate);
  }, [target, duration]);

  return <span>{value}{suffix}</span>;
}

export default function Header({ activeTab, setActiveTab, resolvedToday = 0 }) {
  const [indicatorStyle, setIndicatorStyle] = useState({});
  const tabRefs = useRef({});

  useEffect(() => {
    const el = tabRefs.current[activeTab];
    if (el) {
      setIndicatorStyle({
        left: el.offsetLeft,
        width: el.offsetWidth,
      });
    }
  }, [activeTab]);

  return (
    <header className="sticky top-0 z-50 bg-slate-950/80 backdrop-blur-sm border-b border-white/5 px-6 py-3 flex items-center justify-between">
      {/* Logo */}
      <div className="flex items-center space-x-3">
        <div className="relative">
          <div className="p-2.5 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-xl text-white pulse-glow">
            <ShieldCheck className="h-5 w-5" />
          </div>
        </div>
        <div>
          <h1 className="text-lg font-bold tracking-tight text-white leading-none">
            ResolveAI
          </h1>
          <span className="text-[10px] text-amber-400 font-medium tracking-wide">
            by American Express CodeStreet
          </span>
        </div>
      </div>

      {/* Nav Tabs */}
      <div className="relative flex bg-slate-900/80 p-1 rounded-xl border border-white/5">
        {/* Sliding indicator */}
        <AnimatePresence>
          <motion.div
            className="absolute top-1 bottom-1 rounded-lg bg-gradient-to-r from-blue-600/80 to-indigo-600/80 shadow-lg"
            animate={indicatorStyle}
            transition={{ type: 'spring', stiffness: 400, damping: 35 }}
          />
        </AnimatePresence>

        {NAV_TABS.map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              ref={(el) => (tabRefs.current[tab.id] = el)}
              onClick={() => setActiveTab(tab.id)}
              className={`relative z-10 px-4 py-1.5 rounded-lg text-sm font-medium transition-colors flex items-center gap-2 ${
                isActive ? 'text-white' : 'text-slate-400 hover:text-slate-200'
              }`}
            >
              <Icon className="h-3.5 w-3.5" />
              {tab.label}
            </button>
          );
        })}
      </div>

      {/* Live Counter */}
      <div className="flex items-center gap-2 bg-emerald-500/10 border border-emerald-500/20 px-3 py-1.5 rounded-full">
        <CheckCircle className="h-3.5 w-3.5 text-emerald-400" />
        <span className="text-xs text-emerald-300 font-medium">
          <AnimatedCounter target={resolvedToday} duration={1200} /> disputes resolved today
        </span>
      </div>
    </header>
  );
}
