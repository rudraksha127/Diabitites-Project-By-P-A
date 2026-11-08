import { type FC } from 'react';
import type { FutureRiskTrajectoryPoint } from './types';
import { Sliders } from 'lucide-react';

interface PredictedRiskTrajectoryProps {
  points: FutureRiskTrajectoryPoint[];
  showSimulation?: boolean;
  onOpenWhatIf?: () => void;
}

export const PredictedRiskTrajectory: FC<PredictedRiskTrajectoryProps> = ({
  points,
  showSimulation = true,
  onOpenWhatIf,
}) => {
  const width = 420;
  const height = 180;
  const padding = { top: 25, right: 25, bottom: 30, left: 35 };

  const minR = 0;
  const maxR = 100;

  const scaleX = (i: number) => {
    return padding.left + (i / (points.length - 1)) * (width - padding.left - padding.right);
  };

  const scaleY = (val: number) => {
    return (
      height -
      padding.bottom -
      ((val - minR) / (maxR - minR)) * (height - padding.top - padding.bottom)
    );
  };

  // Build confidence interval ribbon area polygon
  const ciAreaPath = [
    `M ${scaleX(0)} ${scaleY(points[0].ciUpper)}`,
    ...points.map((p, i) => `L ${scaleX(i)} ${scaleY(p.ciUpper)}`),
    ...points
      .slice()
      .reverse()
      .map((p, i) => `L ${scaleX(points.length - 1 - i)} ${scaleY(p.ciLower)}`),
    'Z',
  ].join(' ');

  // Predicted line path
  const predPath = points
    .map((p, i) => `${i === 0 ? 'M' : 'L'} ${scaleX(i)} ${scaleY(p.predictedRisk)}`)
    .join(' ');

  // Simulated path
  const simPath = points
    .map(
      (p, i) =>
        `${i === 0 ? 'M' : 'L'} ${scaleX(i)} ${scaleY(
          p.simulatedRisk !== undefined ? p.simulatedRisk : p.predictedRisk
        )}`
    )
    .join(' ');

  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-2 mb-2">
        <div className="flex items-center gap-2">
          <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide">
            Predicted Risk Over Next 30 Days
          </h3>
          {onOpenWhatIf && (
            <button
              onClick={onOpenWhatIf}
              className="px-2 py-0.5 rounded bg-emerald-50 hover:bg-emerald-100 text-emerald-700 border border-emerald-200 text-[10px] font-bold flex items-center gap-1 transition-colors"
              title="Open Interactive Digital Twin Simulation"
            >
              <Sliders className="w-3 h-3 text-emerald-600" />
              <span>What-If Simulator</span>
            </button>
          )}
        </div>

        <div className="flex items-center gap-3 text-[10px]">
          <span className="flex items-center gap-1 font-semibold text-rose-700">
            <span className="w-2.5 h-2.5 rounded-full bg-rose-500 inline-block" />
            Predicted risk
          </span>
          <span className="flex items-center gap-1 text-slate-500">
            <span className="w-3.5 h-2 bg-rose-100 border border-rose-300 inline-block rounded-xs" />
            95% confidence interval
          </span>
          {showSimulation && (
            <span className="flex items-center gap-1 font-semibold text-emerald-700">
              <span className="w-2.5 h-0.5 border-t-2 border-dashed border-emerald-500 inline-block" />
              With Optimal Intervention
            </span>
          )}
        </div>
      </div>

      <div className="relative w-full overflow-hidden">
        <svg viewBox={`0 0 ${width} ${height}`} className="w-full h-auto">
          {/* Shaded 95% Confidence Interval Ribbon */}
          <path d={ciAreaPath} fill="#ffe4e6" opacity="0.6" />

          {/* Grid lines and labels */}
          {[20, 40, 60, 80, 100].map((val) => (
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

          {/* Predicted Curve */}
          <path d={predPath} fill="none" stroke="#e11d48" strokeWidth="2" strokeLinecap="round" />

          {/* Dotted Green Simulated Intervention Curve */}
          {showSimulation && (
            <path
              d={simPath}
              fill="none"
              stroke="#059669"
              strokeWidth="2"
              strokeDasharray="4 3"
              strokeLinecap="round"
            />
          )}

          {/* Data Points */}
          {points.map((p, i) => (
            <g key={p.label}>
              {/* Baseline Point */}
              <circle
                cx={scaleX(i)}
                cy={scaleY(p.predictedRisk)}
                r="3.5"
                fill="#e11d48"
                stroke="#ffffff"
                strokeWidth="1.5"
              />
              <text
                x={scaleX(i)}
                y={scaleY(p.predictedRisk) - 6}
                fill="#be123c"
                fontSize="8.5"
                fontWeight="bold"
                textAnchor="middle"
              >
                {p.predictedRisk}%
              </text>

              {/* Simulated Point */}
              {showSimulation && p.simulatedRisk !== undefined && (
                <>
                  <circle
                    cx={scaleX(i)}
                    cy={scaleY(p.simulatedRisk)}
                    r="3"
                    fill="#059669"
                    stroke="#ffffff"
                    strokeWidth="1.2"
                  />
                  <text
                    x={scaleX(i)}
                    y={scaleY(p.simulatedRisk) + 12}
                    fill="#047857"
                    fontSize="8"
                    fontWeight="bold"
                    textAnchor="middle"
                  >
                    {p.simulatedRisk}%
                  </text>
                </>
              )}

              {/* X Axis Label */}
              <text
                x={scaleX(i)}
                y={height - 8}
                fill="#64748b"
                fontSize="8.5"
                textAnchor="middle"
              >
                {p.label}
              </text>
            </g>
          ))}
        </svg>
      </div>

      <div className="mt-2 pt-2 border-t border-slate-100 text-[10px] text-slate-500 flex items-center justify-between">
        <span>Temperature Scaled (T=0.849) • CatBoost Occam Variant</span>
        <span className="text-emerald-700 font-semibold">
          Potential Risk Reduction: <strong className="text-emerald-800">-24% in 30 Days</strong>
        </span>
      </div>
    </div>
  );
};
