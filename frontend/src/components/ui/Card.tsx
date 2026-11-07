import type { HTMLAttributes, FC } from 'react';
import { twMerge } from 'tailwind-merge';
import { Badge } from './Badge';

export interface CardProps extends HTMLAttributes<HTMLDivElement> {
  'data-testid'?: string;
}

export const Card: FC<CardProps> = ({ className, children, 'data-testid': testId, ...props }) => {
  return (
    <div
      data-testid={testId}
      className={twMerge('bg-surface-card rounded-lg border border-surface-border shadow-sm p-4', className)}
      {...props}
    >
      {children}
    </div>
  );
};

export interface MetricCardProps {
  title: string;
  value: string | number;
  unit?: string;
  status?: 'stable' | 'review' | 'critical' | 'info' | 'neutral';
  statusText?: string;
  subtitle?: string;
  'data-testid'?: string;
}

export const MetricCard: FC<MetricCardProps> = ({
  title,
  value,
  unit,
  status = 'neutral',
  statusText,
  subtitle,
  'data-testid': testId,
}) => {
  return (
    <Card data-testid={testId} className="flex flex-col justify-between">
      <div className="flex items-center justify-between gap-2 mb-2">
        <span className="text-xs font-medium text-slate-500 uppercase tracking-wide">{title}</span>
        {statusText && (
          <Badge variant={status} size="sm">
            {statusText}
          </Badge>
        )}
      </div>
      <div className="flex items-baseline gap-1 my-1">
        <span className="text-2xl font-bold text-slate-900 tabular-nums">{value}</span>
        {unit && <span className="text-xs font-medium text-slate-500">{unit}</span>}
      </div>
      {subtitle && <p className="text-xs text-slate-500 mt-1">{subtitle}</p>}
    </Card>
  );
};
