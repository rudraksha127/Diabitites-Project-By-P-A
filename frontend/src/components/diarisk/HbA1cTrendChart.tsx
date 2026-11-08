import { type FC } from 'react';
import type { Hba1cTrendPoint } from './types';

interface HbA1cTrendChartProps {
  history: Hba1cTrendPoint[];
}

export const HbA1cTrendChart: FC<HbA1cTrendChartProps> = ({ history }) => {
  // SVG Bar Chart Dimensions
  const width = 320;
  const height = 180;
  const padding = { top: 25, right: 15, bottom: 35, left: 30 };

  const minHba1c = 5.0;
  const maxHba1c = 10.0;
  const targetHba1c = 7.0;

  const chartAreaHeight = height - padding.top - padding.bottom;
  const chartAreaWidth = width - padding.left - padding.right;

  const scaleY = (val: number) => {
    return (
      height -
      padding.bottom -
      ((val - minHba1c) / (maxHba1c - minHba1c)) * chartAreaHeight
    );
  };

  const barWidth = 18;
  const slotWidth = chartAreaWidth / history.length;

  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
      <div className="flex items-center justify-between border-b border-slate-100 pb-2 mb-2">
        <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide">
          HbA1c Trend
        </h3>

        <div className="flex items-center gap-1.5 text-[10px] text-emerald-700 font-semibold">
          <span className="w-4 h-0.5 border-t-2 border-dashed border-emerald-500 inline-block" />
          <span>Target (&lt;7%)</span>
        </div>
      </div>

      <div className="relative w-full overflow-hidden">
        <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-auto">
          {/* Target Reference Line (<7.0%) */}
          <line
            x1={padding.left}
            y1={scaleY(targetHba1c)}
            x2={width - padding.right}
            y2={scaleY(targetHba1c)}
            stroke="#10b981"
            strokeDasharray="4 3"
            strokeWidth="1.5"
          />

          {/* Grid lines and Y-axis labels */}
          {[6, 8, 10].map((val) => (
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
                x={padding.left - 4}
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

          {/* Bars */}
          {history.map((pt, i) => {
            const barX = padding.left + i * slotWidth + (slotWidth - barWidth) / 2;
            const barY = scaleY(pt.value);
            const barH = height - padding.bottom - barY;
            const isRed = pt.isCurrentVisit;

            return (
              <g key={pt.quarterLabel}>
                {/* Value Label above Bar */}
                <text
                  x={barX + barWidth / 2}
                  y={barY - 4}
                  fill={isRed ? '#e11d48' : '#0284c7'}
                  fontSize="8.5"
                  fontWeight="bold"
                  textAnchor="middle"
                >
                  {pt.value}
                </text>

                {/* Bar Rect */}
                <rect
                  x={barX}
                  y={barY}
                  width={barWidth}
                  height={barH}
                  fill={isRed ? '#e11d48' : '#38bdf8'}
                  rx="2"
                  className="transition-all duration-500"
                />

                {/* Quarter X-axis Label */}
                <text
                  x={barX + barWidth / 2}
                  y={height - 18}
                  fill={isRed ? '#991b1b' : '#64748b'}
                  fontSize="7.5"
                  fontWeight={isRed ? 'bold' : 'normal'}
                  textAnchor="middle"
                >
                  {pt.quarterLabel.split(' ')[0]}
                </text>
                <text
                  x={barX + barWidth / 2}
                  y={height - 8}
                  fill="#94a3b8"
                  fontSize="7"
                  textAnchor="middle"
                >
                  {pt.quarterLabel.split(' ')[1]}
                </text>
              </g>
            );
          })}
        </svg>
      </div>
    </div>
  );
};
