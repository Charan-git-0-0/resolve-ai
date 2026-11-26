import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import {
  PieChart, Pie, Cell, Tooltip, ResponsiveContainer,
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Legend
} from 'recharts';

const STATUS_COLORS = {
  PENDING: '#f59e0b',
  UNDER_REVIEW: '#3b82f6',
  RESOLVED: '#10b981',
  ARCHIVED: '#64748b',
};

const REASON_COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ef4444'];

function CustomTooltip({ active, payload }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="bg-slate-900 border border-white/10 rounded-lg px-3 py-2 text-xs shadow-xl">
      <p className="text-slate-200 font-semibold">{payload[0].name}</p>
      <p className="text-slate-400">{payload[0].value} disputes</p>
    </div>
  );
}

function CustomBarTooltip({ active, payload, label }) {
  if (!active || !payload?.length) return null;
  return (
    <div className="bg-slate-900 border border-white/10 rounded-lg px-3 py-2 text-xs shadow-xl">
      <p className="text-slate-400 mb-1">{label}</p>
      <p className="text-blue-300 font-semibold">{payload[0].value} disputes</p>
    </div>
  );
}

export default function DisputeStatsChart({ disputes = [] }) {
  // Build status distribution
  const statusCounts = disputes.reduce((acc, d) => {
    acc[d.status] = (acc[d.status] || 0) + 1;
    return acc;
  }, {});

  const pieData = Object.entries(statusCounts).map(([name, value]) => ({ name, value }));

  // Build reason distribution
  const reasonCounts = disputes.reduce((acc, d) => {
    const key = d.dispute_reason || 'Other';
    acc[key] = (acc[key] || 0) + 1;
    return acc;
  }, {});

  const barData = Object.entries(reasonCounts).map(([name, count]) => ({
    name: name.length > 18 ? name.slice(0, 16) + '…' : name,
    count,
    fullName: name,
  }));

  // Fallback demo data
  const demoPie = [
    { name: 'RESOLVED', value: 31 },
    { name: 'UNDER_REVIEW', value: 7 },
    { name: 'PENDING', value: 4 },
  ];
  const demoBar = [
    { name: 'Item Not Recv…', count: 18, fullName: 'Item Not Received' },
    { name: 'Unauthorized', count: 11, fullName: 'Unauthorized Charge' },
    { name: 'Not As Descr…', count: 8, fullName: 'Not as Described' },
    { name: 'Duplicate Chrg', count: 5, fullName: 'Duplicate Charge' },
  ];

  const usePie = pieData.length > 0 ? pieData : demoPie;
  const useBar = barData.length > 0 ? barData : demoBar;

  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4 }}
      className="grid grid-cols-1 md:grid-cols-2 gap-4"
    >
      {/* Pie chart: Status distribution */}
      <div className="bg-slate-950 border border-white/5 rounded-2xl p-5 shadow-xl">
        <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-widest mb-4">
          Dispute Status Distribution
        </h4>
        <ResponsiveContainer width="100%" height={180}>
          <PieChart>
            <Pie
              data={usePie}
              cx="50%"
              cy="50%"
              innerRadius={45}
              outerRadius={70}
              paddingAngle={3}
              dataKey="value"
              strokeWidth={0}
            >
              {usePie.map((entry) => (
                <Cell
                  key={entry.name}
                  fill={STATUS_COLORS[entry.name] || '#64748b'}
                  opacity={0.9}
                />
              ))}
            </Pie>
            <Tooltip content={<CustomTooltip />} />
          </PieChart>
        </ResponsiveContainer>
        {/* Legend */}
        <div className="flex flex-wrap gap-2 justify-center mt-2">
          {usePie.map((entry) => (
            <div key={entry.name} className="flex items-center gap-1.5 text-[10px] text-slate-400">
              <div
                className="w-2 h-2 rounded-full"
                style={{ background: STATUS_COLORS[entry.name] || '#64748b' }}
              />
              {entry.name} ({entry.value})
            </div>
          ))}
        </div>
      </div>

      {/* Bar chart: Reason codes */}
      <div className="bg-slate-950 border border-white/5 rounded-2xl p-5 shadow-xl">
        <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-widest mb-4">
          Disputes by Reason Code
        </h4>
        <ResponsiveContainer width="100%" height={180}>
          <BarChart data={useBar} margin={{ top: 0, right: 0, left: -20, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" vertical={false} />
            <XAxis
              dataKey="name"
              tick={{ fill: '#64748b', fontSize: 9 }}
              axisLine={false}
              tickLine={false}
            />
            <YAxis
              tick={{ fill: '#64748b', fontSize: 9 }}
              axisLine={false}
              tickLine={false}
              allowDecimals={false}
            />
            <Tooltip content={<CustomBarTooltip />} />
            <Bar dataKey="count" radius={[4, 4, 0, 0]} maxBarSize={36}>
              {useBar.map((_, idx) => (
                <Cell key={idx} fill={REASON_COLORS[idx % REASON_COLORS.length]} opacity={0.85} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </motion.div>
  );
}
