import type { HTMLAttributes, FC } from 'react';
import { clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';

export interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  variant?: 'stable' | 'review' | 'critical' | 'info' | 'neutral';
  size?: 'sm' | 'md';
  'data-testid'?: string;
}

export const Badge: FC<BadgeProps> = ({
  className,
  children,
  variant = 'neutral',
  size = 'md',
  'data-testid': testId,
  ...props
}) => {
  const baseStyles = 'inline-flex items-center font-medium rounded-full border tabular-nums';

  const variants = {
    stable: 'bg-clinical-stable-bg text-clinical-stable-text border-clinical-stable-border',
    review: 'bg-clinical-review-bg text-clinical-review-text border-clinical-review-border',
    critical: 'bg-clinical-critical-bg text-clinical-critical-text border-clinical-critical-border',
    info: 'bg-clinical-info-bg text-clinical-info-text border-clinical-info-border',
    neutral: 'bg-slate-100 text-slate-700 border-slate-200',
  };

  const sizes = {
    sm: 'text-[11px] px-2 py-0.5 leading-none',
    md: 'text-xs px-2.5 py-1 leading-none',
  };

  return (
    <span
      data-testid={testId}
      className={twMerge(clsx(baseStyles, variants[variant], sizes[size], className))}
      {...props}
    >
      {children}
    </span>
  );
};
