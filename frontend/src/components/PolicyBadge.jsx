import React from 'react';

export default function PolicyBadge({ code }) {
  if (!code) return null;
  return (
    <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-violet-500/15 border border-violet-500/30 text-violet-300 text-xs font-bold font-mono tracking-wider">
      <span className="w-1.5 h-1.5 rounded-full bg-violet-400 inline-block" />
      {code}
    </span>
  );
}
