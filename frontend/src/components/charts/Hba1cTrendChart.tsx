'use client';

import React, { useState } from 'react';
import { Hba1cPoint } from '@/types/clinical';

interface Hba1cTrendChartProps {
  points: Hba1cPoint[];
}

export const Hba1cTrendChart: React.FC<Hba1cTrendChartProps> = ({ points }) => {
  const [hoveredIdx, setHoveredIdx] = useState<number | null>(null);

  if (!points || points.length === 0) return null;

  // Coordinate mapping (Width: 480, Height: 170)
  // HbA1c range: 6.0% to 10.0%
  const minV = 6.0;
  const maxV = 10.0;
  const getY = (val: number) => 140 - ((val - minV) / (maxV - minV)) * 120;
  const getX = (i: number) => 40 + (i / (points.length - 1)) * 400;

  const polyPoints = points.map((p, i) => `${getX(i)},${getY(p.value)}`).join(' ');
  const activePoint = hoveredIdx !== null && hoveredIdx < points.length ? points[hoveredIdx] : null;

  return (
    <div className="w-full flex flex-col select-none">
      <div className="flex items-center justify-between mb-3 text-xs">
        <div className="flex items-center gap-2">
          <span className="w-2.5 h-2.5 rounded-full bg-emerald-600 inline-block shadow-2xs"></span>
          <span className="text-slate-700 font-bold">2-Year Quarterly Trajectory</span>
        </div>
        <span className="text-[11px] font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded-full border border-emerald-200">
          ADA Target: &lt; 7.0%
        </span>
      </div>

      <div className="h-44 w-full relative">
        <svg
          viewBox="0 0 480 170"
          className="w-full h-full overflow-visible"
          onMouseLeave={() => setHoveredIdx(null)}
        >
          {/* Target in-range band < 7.0% */}
          <rect
            x="40"
            y={getY(7.0)}
            width="405"
            height={140 - getY(7.0)}
            fill="#10b981"
            fillOpacity="0.05"
          />

          {/* Target line < 7.0% */}
          <line
            x1="40"
            y1={getY(7.0)}
            x2="445"
            y2={getY(7.0)}
            stroke="#10b981"
            strokeDasharray="3 3"
            strokeWidth="1.5"
          />
          <text x="450" y={getY(7.0) + 3} fontSize="9" fontWeight="bold" fill="#059669" className="font-mono">
            7.0%
          </text>

          {/* Grid lines */}
          <line x1="40" y1={getY(9.5)} x2="445" y2={getY(9.5)} stroke="#f1f5f9" strokeDasharray="2 2" />
          <line x1="40" y1={getY(8.5)} x2="445" y2={getY(8.5)} stroke="#f1f5f9" strokeDasharray="2 2" />
          <line x1="40" y1={getY(7.5)} x2="445" y2={getY(7.5)} stroke="#f1f5f9" strokeDasharray="2 2" />
          <line x1="40" y1={getY(6.5)} x2="445" y2={getY(6.5)} stroke="#f1f5f9" strokeDasharray="2 2" />
          <line x1="40" y1="140" x2="445" y2="140" stroke="#e2e8f0" />

          {/* Y Axis labels */}
          <text x="10" y={getY(9.5) + 3} fontSize="9" fill="#94a3b8" className="tabular-nums font-mono">9.5</text>
          <text x="10" y={getY(8.5) + 3} fontSize="9" fill="#94a3b8" className="tabular-nums font-mono">8.5</text>
          <text x="10" y={getY(7.5) + 3} fontSize="9" fill="#94a3b8" className="tabular-nums font-mono">7.5</text>
          <text x="10" y={getY(6.5) + 3} fontSize="9" fill="#94a3b8" className="tabular-nums font-mono">6.5</text>

          {/* Line & Shading */}
          <polyline
            fill="none"
            stroke="#059669"
            strokeWidth="2.5"
            points={polyPoints}
            strokeLinecap="round"
            strokeLinejoin="round"
          />

          {/* Tracking vertical guide */}
          {hoveredIdx !== null && (
            <line
              x1={getX(hoveredIdx)}
              y1="15"
              x2={getX(hoveredIdx)}
              y2="140"
              stroke="#64748b"
              strokeWidth="1.5"
              strokeDasharray="3 3"
            />
          )}

          {points.map((p, i) => {
            const isHovered = hoveredIdx === i;
            const isTargetMet = p.value <= 7.0;
            return (
              <g
                key={i}
                className="cursor-pointer"
                onMouseEnter={() => setHoveredIdx(i)}
              >
                {/* Hover target */}
                <rect x={getX(i) - 15} y="10" width="30" height="135" fill="transparent" />

                {/* Dot */}
                <circle
                  cx={getX(i)}
                  cy={getY(p.value)}
                  r={isHovered ? 5.5 : 4}
                  fill="#ffffff"
                  stroke={isTargetMet ? '#059669' : '#e11d48'}
                  strokeWidth={isHovered ? 2.5 : 2}
                  className="transition-all duration-150"
                />

                {/* Static Value Badge */}
                <text
                  x={getX(i)}
                  y={getY(p.value) - 8}
                  fontSize="9"
                  fontWeight="bold"
                  fill={isTargetMet ? '#047857' : '#be123c'}
                  textAnchor="middle"
                  className="font-mono tabular-nums"
                >
                  {p.value}%
                </text>

                {/* Quarter Label */}
                <text
                  x={getX(i)}
                  y="156"
                  fontSize="9"
                  fill={isHovered ? '#1e293b' : '#94a3b8'}
                  fontWeight={isHovered ? 'bold' : 'normal'}
                  textAnchor="middle"
                  className="font-mono"
                >
                  {p.quarterLabel}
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
              left: `${(getX(hoveredIdx) / 480) * 100}%`,
            }}
          >
            <div className="font-bold text-slate-200">{activePoint.quarterLabel}</div>
            <div className="h-3 w-px bg-slate-700"></div>
            <div
              className={`font-mono font-bold ${
                activePoint.value <= 7.0 ? 'text-emerald-300' : 'text-rose-300'
              }`}
            >
              HbA1c: {activePoint.value}%
            </div>
            <div className="text-[9px] text-slate-400">
              {activePoint.value <= 7.0 ? '✓ In Target' : '⚠ Above Target'}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
