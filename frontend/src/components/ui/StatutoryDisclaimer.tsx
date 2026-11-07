import type { FC } from 'react';
import { ShieldAlert } from 'lucide-react';

export interface StatutoryDisclaimerProps {
  className?: string;
  'data-testid'?: string;
}

export const StatutoryDisclaimer: FC<StatutoryDisclaimerProps> = ({
  className = '',
  'data-testid': testId = 'statutory-disclaimer-watermark',
}) => {
  return (
    <footer
      data-testid={testId}
      className={`bg-slate-100 border-t border-surface-border px-4 py-2 flex items-center justify-center text-xs text-slate-600 select-none ${className}`}
      role="contentinfo"
      aria-label="Statutory Clinical Decision Support Disclaimer"
    >
      <div className="flex items-center gap-2 max-w-4xl text-center">
        <ShieldAlert className="w-3.5 h-3.5 text-slate-500 shrink-0" aria-hidden="true" />
        <span>
          <strong>Non-Device Clinical Decision Support:</strong> Informational Decision Support Only. Treat the Patient, Not the Prediction. Not an autonomous diagnostic device under US FDA 520(o) and CDSCO Medical Device Rules 2017. Sovereign Hosting Cloudflare Edge &amp; Zoho Cloud (India Data Centers).
        </span>
      </div>
    </footer>
  );
};
