import React, { useEffect, useState, useRef } from 'react';

const SIZE = 120;
const STROKE = 10;
const R = (SIZE - STROKE) / 2;
const CIRCUMFERENCE = 2 * Math.PI * R;

export default function ConfidenceGauge({ score = 0 }) {
  const [animatedScore, setAnimatedScore] = useState(0);
  const rafRef = useRef(null);

  useEffect(() => {
    const start = performance.now();
    const duration = 1200;
    const animate = (now) => {
      const elapsed = now - start;
      const progress = Math.min(elapsed / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      setAnimatedScore(parseFloat((eased * score).toFixed(1)));
      if (progress < 1) rafRef.current = requestAnimationFrame(animate);
    };
    rafRef.current = requestAnimationFrame(animate);
    return () => cancelAnimationFrame(rafRef.current);
  }, [score]);

  const fraction = animatedScore / 100;
  const dashOffset = CIRCUMFERENCE * (1 - fraction);

  const getColor = (s) => {
    if (s >= 80) return '#10b981'; // emerald
    if (s >= 60) return '#3b82f6'; // blue
    if (s >= 40) return '#f59e0b'; // amber
    return '#ef4444'; // red
  };
  const color = getColor(animatedScore);

  return (
    <div className="flex flex-col items-center gap-1">
      <svg width={SIZE} height={SIZE} viewBox={`0 0 ${SIZE} ${SIZE}`} className="-rotate-90">
        {/* Track */}
        <circle
          cx={SIZE / 2}
          cy={SIZE / 2}
          r={R}
          fill="none"
          stroke="#1e293b"
          strokeWidth={STROKE}
        />
        {/* Arc */}
        <circle
          cx={SIZE / 2}
          cy={SIZE / 2}
          r={R}
          fill="none"
          stroke={color}
          strokeWidth={STROKE}
          strokeDasharray={CIRCUMFERENCE}
          strokeDashoffset={dashOffset}
          strokeLinecap="round"
          style={{ transition: 'stroke 0.5s ease', filter: `drop-shadow(0 0 6px ${color}88)` }}
        />
        {/* Center text — rotated back */}
        <text
          x={SIZE / 2}
          y={SIZE / 2}
          textAnchor="middle"
          dominantBaseline="middle"
          transform={`rotate(90 ${SIZE / 2} ${SIZE / 2})`}
          fill={color}
          fontSize="22"
          fontWeight="900"
          fontFamily="monospace"
        >
          {Math.floor(animatedScore)}
        </text>
        <text
          x={SIZE / 2}
          y={SIZE / 2 + 16}
          textAnchor="middle"
          dominantBaseline="middle"
          transform={`rotate(90 ${SIZE / 2} ${SIZE / 2})`}
          fill="#94a3b8"
          fontSize="10"
          fontFamily="sans-serif"
        >
          / 100
        </text>
      </svg>
      <p className="text-[10px] text-slate-400 font-medium tracking-wide uppercase">Confidence</p>
    </div>
  );
}
