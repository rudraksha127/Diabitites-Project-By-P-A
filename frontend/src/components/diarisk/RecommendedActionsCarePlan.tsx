import { type FC } from 'react';
import type { RecommendedActionItem } from './types';
import { Sparkles, FileText, Send } from 'lucide-react';

interface RecommendedActionsCarePlanProps {
  actions: RecommendedActionItem[];
  onOpenSoapModal?: () => void;
  onOpenWhatsAppModal?: () => void;
}

export const RecommendedActionsCarePlan: FC<RecommendedActionsCarePlanProps> = ({
  actions,
  onOpenSoapModal,
  onOpenWhatsAppModal,
}) => {
  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs p-4 flex flex-col justify-between">
      <div>
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-100 pb-2 mb-3">
          <div className="flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-blue-600" />
            <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide">
              Recommended Actions (AI Suggestions)
            </h3>
          </div>

          {/* Quick Doctor Actions */}
          <div className="flex items-center gap-1.5">
            {onOpenSoapModal && (
              <button
                onClick={onOpenSoapModal}
                className="px-2 py-1 rounded bg-slate-100 hover:bg-slate-200 text-slate-700 text-[10px] font-bold flex items-center gap-1 transition-colors"
                title="Generate and copy clinical SOAP consultation note"
              >
                <FileText className="w-3 h-3 text-slate-500" />
                <span>SOAP Note</span>
              </button>
            )}

            {onOpenWhatsAppModal && (
              <button
                onClick={onOpenWhatsAppModal}
                className="px-2 py-1 rounded bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-200 text-[10px] font-bold flex items-center gap-1 transition-colors"
                title="Generate bilingual Hindi/English patient action card for WhatsApp"
              >
                <Send className="w-3 h-3 text-emerald-600" />
                <span>WhatsApp Card</span>
              </button>
            )}
          </div>
        </div>

        <ul className="space-y-2.5 text-xs">
          {actions.map((act, i) => (
            <li key={act.id} className="flex items-start gap-2.5">
              <span className="w-5 h-5 rounded-full bg-blue-50 text-blue-600 border border-blue-200 flex items-center justify-center shrink-0 text-[10px] font-bold mt-0.5">
                {i + 1}
              </span>
              <div>
                <p className="font-semibold text-slate-800 leading-snug">{act.title}</p>
                <p className="text-[11px] text-slate-500 mt-0.5 leading-relaxed">{act.description}</p>
              </div>
            </li>
          ))}
        </ul>
      </div>

      <div className="mt-3 pt-2.5 border-t border-slate-100 flex items-center justify-between text-[10px] text-slate-400">
        <span>Non-Device CDS • Clinician retains 100% final prescription authority</span>
        <span className="font-semibold text-blue-600">RSSDI 2024 / ADA Aligned</span>
      </div>
    </div>
  );
};
