'use client';

import React, { useState } from 'react';
import { GlucosePoint } from '@/types/clinical';

interface GlucoseTrendChartProps {
  points: GlucosePoint[];
}

export const GlucoseTrendChart: React.FC<GlucoseTrendChartProps> = ({ points }) => {
  const [hoveredIdx, setHoveredIdx] = useState<number | null>(null);
  const [rangeFilter, setRangeFilter] = useState<'30D' | '14D' | '7D'>('30D');

  if (!points || points.length === 0) return null;

  // Filter points according to range
  const displayPoints =
    rangeFilter === '7D'
      ? points.slice(-4)
      : rangeFilter === '14D'
      ? points.slice(-7)
      : points;

  // Coordinate mapping (Width: 520, Height: 170)
  // Normal Glucose range: 70 to 300 mg/dL
  const minG = 80;
  const maxG = 280;
  const getY = (val: number) => 145 - ((val - minG) / (maxG - minG)) * 125;
  const getX = (i: number) => 45 + (i / (displayPoints.length - 1)) * 440;

  const fastingPoints = displayPoints.map((p, i) => `${getX(i)},${getY(p.fasting)}`).join(' ');
  const postMealPoints = displayPoints.map((p, i) => `${getX(i)},${getY(p.postMeal)}`).join(' ');

  const activePoint = hoveredIdx !== null && hoveredIdx < displayPoints.length ? displayPoints[hoveredIdx] : null;

  return (
    <div className="w-full flex flex-col select-none">
      {/* Legend & Filter Controls */}
      <div className="flex flex-wrap items-center justify-between gap-2 mb-3 text-xs">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-blue-600 inline-block shadow-2xs"></span>
            <span className="text-slate-700 font-bold">Fasting</span>
          </div>
          <div className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-full bg-purple-600 inline-block shadow-2xs"></span>
            <span className="text-slate-700 font-bold">Post-Meal</span>
          </div>
          <div className="hidden sm:flex items-center gap-1.5 text-slate-400 font-mono text-[11px]">
            <span className="w-2 h-2 rounded-xs bg-emerald-500/20 border border-emerald-500/40"></span>
            <span>Target (70–140 mg/dL)</span>
          </div>
        </div>

        {/* Range Toggle */}
        <div className="flex items-center gap-1 bg-slate-100 p-0.5 rounded-lg text-[10px] font-bold">
          {(['7D', '14D', '30D'] as const).map((r) => (
            <button
              key={r}
              onClick={() => {
                setRangeFilter(r);
                setHoveredIdx(null);
              }}
              className={`px-2 py-0.5 rounded-md transition ${
                rangeFilter === r
                  ? 'bg-white text-slate-900 shadow-2xs'
                  : 'text-slate-500 hover:text-slate-900'
              }`}
            >
              {r}
            </button>
          ))}
        </div>
      </div>

      {/* SVG Canvas with Interactive Hover */}
      <div className="h-44 w-full relative">
        <svg
          viewBox="0 0 520 170"
          className="w-full h-full overflow-visible"
          onMouseLeave={() => setHoveredIdx(null)}
        >
          {/* Target in-range band shading (70-140 mg/dL) */}
          <rect
            x="40"
            y={getY(140)}
            width="450"
            height={getY(70) - getY(140)}
            fill="#10b981"
            fillOpacity="0.06"
          />
          <line
            x1="40"
            y1={getY(140)}
            x2="490"
            y2={getY(140)}
            stroke="#10b981"
            strokeWidth="1"
            strokeDasharray="3 3"
            strokeOpacity="0.5"
          />

          {/* Reference Grid lines */}
          <line x1="40" y1={getY(250)} x2="490" y2={getY(250)} stroke="#f1f5f9" strokeDasharray="2 2" />
          <line x1="40" y1={getY(200)} x2="490" y2={getY(200)} stroke="#f1f5f9" strokeDasharray="2 2" />
          <line x1="40" y1={getY(150)} x2="490" y2={getY(150)} stroke="#f1f5f9" strokeDasharray="2 2" />
          <line x1="40" y1={getY(100)} x2="490" y2={getY(100)} stroke="#f1f5f9" strokeDasharray="2 2" />
          <line x1="40" y1="145" x2="490" y2="145" stroke="#e2e8f0" strokeWidth="1" />

          {/* Y Axis labels */}
          <text x="10" y={getY(250) + 3} fontSize="9" fill="#94a3b8" className="tabular-nums font-mono">250</text>
          <text x="10" y={getY(200) + 3} fontSize="9" fill="#94a3b8" className="tabular-nums font-mono">200</text>
          <text x="10" y={getY(150) + 3} fontSize="9" fill="#94a3b8" className="tabular-nums font-mono">150</text>
          <text x="10" y={getY(100) + 3} fontSize="9" fill="#94a3b8" className="tabular-nums font-mono">100</text>

          {/* Trend Polylines */}
          <polyline fill="none" stroke="#2563eb" strokeWidth="2.5" points={fastingPoints} strokeLinecap="round" strokeLinejoin="round" />
          <polyline fill="none" stroke="#9333ea" strokeWidth="2.5" points={postMealPoints} strokeLinecap="round" strokeLinejoin="round" />

          {/* Vertical Tracking Line on Hover */}
          {hoveredIdx !== null && (
            <line
              x1={getX(hoveredIdx)}
              y1="15"
              x2={getX(hoveredIdx)}
              y2="145"
              stroke="#64748b"
              strokeWidth="1.5"
              strokeDasharray="3 3"
            />
          )}

          {/* Data Points */}
          {displayPoints.map((p, i) => {
            const isHovered = hoveredIdx === i;
            return (
              <g
                key={`point-${i}`}
                className="cursor-pointer"
                onMouseEnter={() => setHoveredIdx(i)}
              >
                {/* Invisible hover capture area */}
                <rect
                  x={getX(i) - 15}
                  y="10"
                  width="30"
                  height="140"
                  fill="transparent"
                />

                {/* Fasting Dot */}
                <circle
                  cx={getX(i)}
                  cy={getY(p.fasting)}
                  r={isHovered ? 5 : 3.5}
                  fill="#ffffff"
                  stroke="#2563eb"
                  strokeWidth={isHovered ? 2.5 : 2}
                  className="transition-all duration-150"
                />

                {/* Post-Meal Dot */}
                <circle
                  cx={getX(i)}
                  cy={getY(p.postMeal)}
                  r={isHovered ? 5 : 3.5}
                  fill="#ffffff"
                  stroke="#9333ea"
                  strokeWidth={isHovered ? 2.5 : 2}
                  className="transition-all duration-150"
                />

                {/* Date Label */}
                <text
                  x={getX(i)}
                  y="162"
                  fontSize="9"
                  fill={isHovered ? '#1e293b' : '#94a3b8'}
                  fontWeight={isHovered ? 'bold' : 'normal'}
                  textAnchor="middle"
                  className="font-mono"
                >
                  {p.label}
                </text>
              </g>
            );
          })}
        </svg>

        {/* Floating Tooltip Pill */}
        {activePoint && hoveredIdx !== null && (
          <div
            className="absolute -top-3 z-20 pointer-events-none transform -translate-x-1/2 bg-slate-900/95 text-white text-[10px] px-2.5 py-1.5 rounded-lg shadow-xl backdrop-blur-xs flex items-center gap-2 border border-slate-700 animate-slide-in"
            style={{
              left: `${(getX(hoveredIdx) / 520) * 100}%`,
            }}
          >
            <div className="font-bold text-slate-200">{activePoint.label}</div>
            <div className="h-3 w-px bg-slate-700"></div>
            <div className="text-blue-300 font-mono font-bold">
              F: {activePoint.fasting} <span className="text-[9px] text-slate-400 font-normal">mg/dL</span>
            </div>
            <div className="text-purple-300 font-mono font-bold">
              PM: {activePoint.postMeal} <span className="text-[9px] text-slate-400 font-normal">mg/dL</span>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
