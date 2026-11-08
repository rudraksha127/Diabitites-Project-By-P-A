import { type FC } from 'react';
import type { Hba1cTwoYearTrendPoint } from './types';

interface Hba1cTwoYearTrendChartProps {
  history: Hba1cTwoYearTrendPoint[];
}

export const Hba1cTwoYearTrendChart: FC<Hba1cTwoYearTrendChartProps> = ({ history }) => {
  const width = 360;
  const height = 180;
  const padding = { top: 20, right: 25, bottom: 30, left: 35 };

  const minY = 5.5;
  const maxY = 10.0;

  const scaleX = (i: number) => {
    return padding.left + (i / (history.length - 1)) * (width - padding.left - padding.right);
  };

  const scaleY = (val: number) => {
    return (
      height -
      padding.bottom -
      ((val - minY) / (maxY - minY)) * (height - padding.top - padding.bottom)
    );
  };

  // Target 7.0% line
  const targetY = scaleY(7.0);
  const eightY = scaleY(8.0);

  // Background zone heights
  const redZoneTop = scaleY(maxY);
  const redZoneHeight = eightY - redZoneTop;

  const amberZoneTop = eightY;
  const amberZoneHeight = targetY - eightY;

  const greenZoneTop = targetY;
  const greenZoneHeight = scaleY(minY) - targetY;

  // Build trend line path
  const linePath = history
    .map((p, i) => `${i === 0 ? 'M' : 'L'} ${scaleX(i)} ${scaleY(p.value)}`)
    .join(' ');

  // Build shaded area path under the line
  const areaPath = `${linePath} L ${scaleX(history.length - 1)} ${scaleY(minY)} L ${scaleX(0)} ${scaleY(minY)} Z`;

  return (
    <div className="bg-white rounded-xl border border-slate-200/90 shadow-[0_1px_3px_rgba(0,0,0,0.03)] p-4 flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between border-b border-slate-100 pb-2 mb-2">
          <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide">
            HbA1c Trend (Quarterly Last 2 Years)
          </h3>
          <span className="text-[10px] text-emerald-700 font-bold bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
            Target: &lt; 7.0%
          </span>
        </div>

        <div className="relative w-full overflow-hidden">
          <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-auto">
            <defs>
              <linearGradient id="hba1cAreaGrad" x1="0%" y1="0%" x2="0%" y2="100%">
                <stop offset="0%" stopColor="#3b82f6" stopOpacity="0.25" />
                <stop offset="100%" stopColor="#3b82f6" stopOpacity="0.02" />
              </linearGradient>
            </defs>

            {/* Background Color Zones (Red > 8.0, Amber 7.0-8.0, Green < 7.0) */}
            <rect
              x={padding.left}
              y={redZoneTop}
              width={width - padding.left - padding.right}
              height={redZoneHeight}
              fill="rgba(244, 63, 94, 0.08)"
            />
            <rect
              x={padding.left}
              y={amberZoneTop}
              width={width - padding.left - padding.right}
              height={amberZoneHeight}
              fill="rgba(245, 158, 11, 0.08)"
            />
            <rect
              x={padding.left}
              y={greenZoneTop}
              width={width - padding.left - padding.right}
              height={greenZoneHeight}
              fill="rgba(16, 185, 129, 0.08)"
            />

            {/* Target 7.0% Dashed Line */}
            <line
              x1={padding.left}
              y1={targetY}
              x2={width - padding.right}
              y2={targetY}
              stroke="#0d9488"
              strokeWidth="1.5"
              strokeDasharray="4 3"
            />
            <text
              x={width - padding.right - 2}
              y={targetY - 3}
              textAnchor="end"
              fill="#0f766e"
              fontSize="8"
              fontWeight="bold"
            >
              Target: 7.0%
            </text>

            {/* Shaded Area under Curve */}
            <path d={areaPath} fill="url(#hba1cAreaGrad)" />

            {/* Trend Line */}
            <path
              d={linePath}
              fill="none"
              stroke="#1e293b"
              strokeWidth="2.5"
              strokeLinecap="round"
              strokeLinejoin="round"
            />

            {/* Data Dots & Value Labels */}
            {history.map((p, i) => {
              const cx = scaleX(i);
              const cy = scaleY(p.value);
              const isBelowTarget = p.value <= 7.0;
              return (
                <g key={i}>
                  <circle
                    cx={cx}
                    cy={cy}
                    r={3.5}
                    fill={isBelowTarget ? '#10b981' : '#1e293b'}
                    stroke="#ffffff"
                    strokeWidth="1.5"
                  />
                  <text
                    x={cx}
                    y={cy - 6}
                    textAnchor="middle"
                    fill={isBelowTarget ? '#047857' : '#1e293b'}
                    fontSize="8.5"
                    fontWeight="bold"
                  >
                    {p.value}
                  </text>
                </g>
              );
            })}

            {/* Y-Axis Labels */}
            {[6.0, 7.0, 8.0, 9.0, 10.0].map((val) => (
              <text
                key={val}
                x={padding.left - 5}
                y={scaleY(val) + 3}
                textAnchor="end"
                fill="#94a3b8"
                fontSize="8"
                fontFamily="monospace"
              >
                {val.toFixed(1)}
              </text>
            ))}

            {/* X-Axis Quarter Labels */}
            {history.map((p, i) => (
              <text
                key={i}
                x={scaleX(i)}
                y={height - 12}
                textAnchor="middle"
                fill="#64748b"
                fontSize="7.5"
                fontWeight="500"
              >
                {p.quarter}
              </text>
            ))}
          </svg>
        </div>
      </div>

      <div className="mt-1 pt-1.5 border-t border-slate-100 flex items-center justify-between text-[10px] text-slate-500">
        <span>Baseline: <strong className="text-slate-800">9.1% (Q2 Y1)</strong></span>
        <span>Latest: <strong className="text-emerald-700">6.4% (Controlled)</strong></span>
      </div>
    </div>
  );
};
