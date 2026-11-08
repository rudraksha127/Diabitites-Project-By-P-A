import { type FC } from 'react';
import type { GlucoseTrendPoint } from './types';

interface GlucoseTrendChartProps {
  points: GlucoseTrendPoint[];
}

export const GlucoseTrendChart: FC<GlucoseTrendChartProps> = ({ points }) => {
  // SVG Chart Geometry
  const width = 420;
  const height = 180;
  const padding = { top: 20, right: 20, bottom: 30, left: 35 };

  const minGlucose = 50;
  const maxGlucose = 250;

  const scaleX = (index: number) => {
    return padding.left + (index / (points.length - 1)) * (width - padding.left - padding.right);
  };

  const scaleY = (val: number) => {
    return (
      height -
      padding.bottom -
      ((val - minGlucose) / (maxGlucose - minGlucose)) * (height - padding.top - padding.bottom)
    );
  };

  // Target Range Band: 70 mg/dL to 140 mg/dL
  const targetBandTop = scaleY(140);
  const targetBandHeight = scaleY(70) - targetBandTop;

  // Build SVG Path strings for Fasting (blue) and Post-Meal (red)
  const fastingPath = points
    .map((p, i) => `${i === 0 ? 'M' : 'L'} ${scaleX(i)} ${scaleY(p.fasting)}`)
    .join(' ');

  const postMealPath = points
    .map((p, i) => `${i === 0 ? 'M' : 'L'} ${scaleX(i)} ${scaleY(p.postMeal)}`)
    .join(' ');

  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
      {/* Header & Legend */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-2 mb-2">
        <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide">
          Glucose Trend (Last 14 Days)
        </h3>

        <div className="flex items-center gap-3 text-[10px]">
          <span className="flex items-center gap-1 font-semibold text-blue-700">
            <span className="w-2.5 h-2.5 rounded-full bg-blue-600 inline-block" />
            Fasting
          </span>
          <span className="flex items-center gap-1 font-semibold text-rose-700">
            <span className="w-2.5 h-2.5 rounded-full bg-rose-500 inline-block" />
            Post-meal
          </span>
          <span className="flex items-center gap-1 text-slate-600">
            <span className="w-3.5 h-2 bg-emerald-100 border border-emerald-300 inline-block rounded-xs" />
            Target range (70-140)
          </span>
        </div>
      </div>

      {/* SVG Canvas */}
      <div className="relative w-full overflow-hidden">
        <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-auto">
          {/* Target Range Band (Green Shading) */}
          <rect
            x={padding.left}
            y={targetBandTop}
            width={width - padding.left - padding.right}
            height={targetBandHeight}
            fill="#ecfdf5"
            stroke="#d1fae5"
            strokeWidth="0.75"
          />

          {/* Grid lines and Y-axis labels */}
          {[80, 140, 200].map((val) => (
            <g key={val}>
              <line
                x1={padding.left}
                y1={scaleY(val)}
                x2={width - padding.right}
                y2={scaleY(val)}
                stroke="#e2e8f0"
                strokeDasharray="3 3"
                strokeWidth="0.75"
              />
              <text
                x={padding.left - 6}
                y={scaleY(val) + 3}
                fill="#94a3b8"
                fontSize="9"
                textAnchor="end"
                fontFamily="monospace"
              >
                {val}
              </text>
            </g>
          ))}

          {/* Lines */}
          <path d={fastingPath} fill="none" stroke="#2563eb" strokeWidth="2" strokeLinecap="round" />
          <path d={postMealPath} fill="none" stroke="#e11d48" strokeWidth="2" strokeLinecap="round" />

          {/* Points */}
          {points.map((p, i) => (
            <g key={p.date}>
              {/* Fasting Dot */}
              <circle cx={scaleX(i)} cy={scaleY(p.fasting)} r="3" fill="#2563eb" stroke="#ffffff" strokeWidth="1" />
              {/* Post-Meal Dot */}
              <circle cx={scaleX(i)} cy={scaleY(p.postMeal)} r="3" fill="#e11d48" stroke="#ffffff" strokeWidth="1" />
            </g>
          ))}

          {/* X-Axis Day Labels (Alternating to avoid overlap) */}
          {points.map((p, i) => {
            if (i % 2 !== 0 && i !== points.length - 1) return null;
            return (
              <text
                key={p.dayLabel}
                x={scaleX(i)}
                y={height - 8}
                fill="#64748b"
                fontSize="9"
                textAnchor="middle"
              >
                {p.dayLabel}
              </text>
            );
          })}
        </svg>
      </div>
    </div>
  );
};
