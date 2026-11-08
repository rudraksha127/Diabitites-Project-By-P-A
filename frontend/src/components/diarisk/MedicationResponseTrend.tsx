import { type FC } from 'react';
import type { MedicationResponseTrendPoint } from './types';

interface MedicationResponseTrendProps {
  changeDateLabel: string;
  points: MedicationResponseTrendPoint[];
}

export const MedicationResponseTrend: FC<MedicationResponseTrendProps> = ({
  changeDateLabel,
  points,
}) => {
  const width = 420;
  const height = 180;
  const padding = { top: 25, right: 20, bottom: 30, left: 35 };

  const minG = 50;
  const maxG = 300;

  const scaleX = (i: number) => {
    return padding.left + (i / (points.length - 1)) * (width - padding.left - padding.right);
  };

  const scaleY = (val: number) => {
    return (
      height -
      padding.bottom -
      ((val - minG) / (maxG - minG)) * (height - padding.top - padding.bottom)
    );
  };

  // Find index of medication change (e.g. index 3 is 2025-01-01)
  const changeIndex = points.findIndex((p) => !p.isBeforeChange);
  const changeX = scaleX(changeIndex >= 0 ? changeIndex : 3);

  // Path for Before Change
  const beforeIdxs = points
    .map((p, i) => (p.isBeforeChange ? i : -1))
    .filter((idx) => idx !== -1);

  const beforePath = beforeIdxs
    .map((idx, pos) => `${pos === 0 ? 'M' : 'L'} ${scaleX(idx)} ${scaleY(points[idx].glucose)}`)
    .join(' ');

  // Connect last before point to first after point for visual continuity
  const afterIdxs = points
    .map((p, i) => (!p.isBeforeChange ? i : -1))
    .filter((idx) => idx !== -1);

  const afterPath = [
    `M ${scaleX(beforeIdxs[beforeIdxs.length - 1])} ${scaleY(
      points[beforeIdxs[beforeIdxs.length - 1]].glucose
    )}`,
    ...afterIdxs.map((idx) => `L ${scaleX(idx)} ${scaleY(points[idx].glucose)}`),
  ].join(' ');

  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-2 mb-2">
        <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide">
          Medication Response Trend
        </h3>

        <div className="flex items-center gap-3 text-[10px]">
          <span className="flex items-center gap-1 font-semibold text-blue-700">
            <span className="w-2.5 h-2.5 rounded-full bg-blue-600 inline-block" />
            Before change
          </span>
          <span className="flex items-center gap-1 font-semibold text-rose-700">
            <span className="w-2.5 h-2.5 rounded-full bg-rose-500 inline-block" />
            After change
          </span>
        </div>
      </div>

      <div className="relative w-full overflow-hidden">
        <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-auto">
          {/* Y Grid lines and labels */}
          {[100, 150, 200, 250].map((val) => (
            <g key={val}>
              <line
                x1={padding.left}
                y1={scaleY(val)}
                x2={width - padding.right}
                y2={scaleY(val)}
                stroke="#f1f5f9"
                strokeWidth="0.75"
              />
              <text
                x={padding.left - 5}
                y={scaleY(val) + 3}
                fill="#94a3b8"
                fontSize="8.5"
                textAnchor="end"
                fontFamily="monospace"
              >
                {val}
              </text>
            </g>
          ))}

          {/* Vertical Medication Change Divider */}
          <line
            x1={changeX}
            y1={padding.top}
            x2={changeX}
            y2={height - padding.bottom}
            stroke="#94a3b8"
            strokeDasharray="3 3"
            strokeWidth="1.2"
          />

          <text
            x={changeX + 5}
            y={padding.top + 8}
            fill="#475569"
            fontSize="8"
            fontWeight="bold"
          >
            {changeDateLabel}
          </text>

          {/* Lines */}
          <path d={beforePath} fill="none" stroke="#2563eb" strokeWidth="2" strokeLinecap="round" />
          <path d={afterPath} fill="none" stroke="#e11d48" strokeWidth="2" strokeLinecap="round" />

          {/* Points */}
          {points.map((p, i) => (
            <circle
              key={p.date}
              cx={scaleX(i)}
              cy={scaleY(p.glucose)}
              r="3"
              fill={p.isBeforeChange ? '#2563eb' : '#e11d48'}
              stroke="#ffffff"
              strokeWidth="1"
            />
          ))}

          {/* Month labels along X axis */}
          <text x={scaleX(1)} y={height - 8} fill="#64748b" fontSize="8.5" textAnchor="middle">
            Dec 2024
          </text>
          <text x={scaleX(4)} y={height - 8} fill="#64748b" fontSize="8.5" textAnchor="middle">
            Jan 2025
          </text>
          <text x={scaleX(7)} y={height - 8} fill="#64748b" fontSize="8.5" textAnchor="middle">
            Feb 2025
          </text>
          <text x={scaleX(9)} y={height - 8} fill="#64748b" fontSize="8.5" textAnchor="middle">
            Mar 2025
          </text>
        </svg>
      </div>
    </div>
  );
};
