import { useState, type FC } from 'react';
import { AlertCircle, Copy, Check } from 'lucide-react';
import { ProblemDetails } from '../../api/types';
import { Button } from './Button';

export interface ErrorDisplayProps {
  problem: ProblemDetails;
  onRetry?: () => void;
  'data-testid'?: string;
}

export const ErrorDisplay: FC<ErrorDisplayProps> = ({
  problem,
  onRetry,
  'data-testid': testId = 'error-problem-details',
}) => {
  const [copied, setCopied] = useState(false);

  const copyCorrelationId = () => {
    if (problem.correlation_id) {
      navigator.clipboard.writeText(problem.correlation_id);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  return (
    <div
      data-testid={testId}
      className="bg-clinical-critical-bg border border-clinical-critical-border rounded-lg p-4 text-clinical-critical-text"
      role="alert"
    >
      <div className="flex items-start gap-3">
        <AlertCircle className="w-5 h-5 shrink-0 mt-0.5 text-clinical-critical-text" aria-hidden="true" />
        <div className="flex-1">
          <div className="flex items-center justify-between">
            <h3 className="font-semibold text-sm">{problem.title}</h3>
            <span className="text-xs font-mono bg-white/60 border border-clinical-critical-border px-1.5 py-0.5 rounded">
              {problem.error_code}
            </span>
          </div>
          <p className="text-xs mt-1 text-slate-700">{problem.detail}</p>

          {problem.invalid_params && problem.invalid_params.length > 0 && (
            <div className="mt-2 text-xs bg-white/70 border border-clinical-critical-border rounded p-2">
              <strong className="block mb-1 text-slate-800">Invalid Parameters:</strong>
              <ul className="list-disc pl-4 space-y-0.5 text-slate-700">
                {problem.invalid_params.map((param, idx) => (
                  <li key={idx}>
                    <code className="font-mono text-[11px] font-semibold">{param.name}</code>: {param.reason}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {problem.correlation_id && (
            <div className="flex items-center gap-2 mt-3 pt-2 border-t border-clinical-critical-border/50 text-[11px] text-slate-600">
              <span>Trace ID: <code className="font-mono">{problem.correlation_id}</code></span>
              <button
                onClick={copyCorrelationId}
                className="inline-flex items-center gap-1 hover:text-slate-900 focus:outline-none"
                title="Copy trace ID"
              >
                {copied ? <Check className="w-3 h-3 text-green-600" /> : <Copy className="w-3 h-3" />}
                <span className="sr-only">Copy Trace ID</span>
              </button>
            </div>
          )}

          {onRetry && (
            <div className="mt-3">
              <Button size="sm" variant="outline" onClick={onRetry}>
                Retry Action
              </Button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
