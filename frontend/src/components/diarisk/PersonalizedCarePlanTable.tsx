import { type FC } from 'react';
import type { CarePlanChecklistItem } from './types';
import { Eye, Footprints, Activity, Droplet, Heart, Clock, Check, AlertTriangle } from 'lucide-react';

interface PersonalizedCarePlanTableProps {
  items: CarePlanChecklistItem[];
  onOpenSoapNote?: () => void;
}

export const PersonalizedCarePlanTable: FC<PersonalizedCarePlanTableProps> = ({
  items,
  onOpenSoapNote,
}) => {
  const getExamIcon = (iconName: CarePlanChecklistItem['icon']) => {
    switch (iconName) {
      case 'eye':
        return <Eye className="w-4 h-4 text-purple-600" />;
      case 'foot':
        return <Footprints className="w-4 h-4 text-emerald-600" />;
      case 'kidney':
        return <Activity className="w-4 h-4 text-blue-600" />;
      case 'lipid':
        return <Droplet className="w-4 h-4 text-amber-600" />;
      case 'bp':
        return <Heart className="w-4 h-4 text-rose-600" />;
      default:
        return <Activity className="w-4 h-4 text-slate-600" />;
    }
  };

  const getStatusBadge = (statusType: CarePlanChecklistItem['statusType'], text: string) => {
    switch (statusType) {
      case 'due_soon':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-50 text-amber-800 border border-amber-200">
            <span>{text}</span>
            <Clock className="w-3 h-3 text-amber-600" />
          </span>
        );
      case 'completed':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-800 border border-emerald-200">
            <span>{text}</span>
            <Check className="w-3 h-3 text-emerald-600" />
          </span>
        );
      case 'stable':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-50 text-blue-800 border border-blue-200">
            <span>{text}</span>
            <Activity className="w-3 h-3 text-blue-600" />
          </span>
        );
      case 'due_urgent':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-rose-50 text-rose-800 border border-rose-200">
            <span>{text}</span>
            <AlertTriangle className="w-3 h-3 text-rose-600" />
          </span>
        );
      case 'controlled':
        return (
          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-50 text-emerald-800 border border-emerald-200">
            <span>{text}</span>
            <Check className="w-3 h-3 text-emerald-600" />
          </span>
        );
    }
  };

  return (
    <div className="bg-white rounded-xl border border-slate-200/90 shadow-[0_1px_3px_rgba(0,0,0,0.03)] p-4 flex flex-col justify-between">
      <div>
        <div className="flex items-center justify-between border-b border-slate-100 pb-2 mb-2">
          <h3 className="text-xs font-bold text-slate-800 uppercase tracking-wide">
            Personalized Care Plan
          </h3>
          <span className="text-[10px] text-slate-400 font-mono">ADA/ICMR Preventive Protocols</span>
        </div>

        <div className="divide-y divide-slate-100 text-xs">
          {items.map((item) => (
            <div
              key={item.id}
              className="py-2 px-1 flex items-center justify-between gap-3 hover:bg-slate-50/70 rounded-md transition-colors"
            >
              <div className="flex items-center gap-2.5 min-w-0">
                <div className="w-6 h-6 rounded-md bg-slate-100 flex items-center justify-center shrink-0">
                  {getExamIcon(item.icon)}
                </div>
                <span className="font-semibold text-slate-800 truncate">{item.testName}</span>
              </div>

              <div className="shrink-0">{getStatusBadge(item.statusType, item.statusText)}</div>
            </div>
          ))}
        </div>
      </div>

      {onOpenSoapNote && (
        <div className="mt-2.5 pt-2 border-t border-slate-100 flex justify-end">
          <button
            type="button"
            onClick={onOpenSoapNote}
            className="text-[11px] font-semibold text-blue-600 hover:text-blue-800 transition-colors"
          >
            Review Annual Orders in SOAP Note →
          </button>
        </div>
      )}
    </div>
  );
};
