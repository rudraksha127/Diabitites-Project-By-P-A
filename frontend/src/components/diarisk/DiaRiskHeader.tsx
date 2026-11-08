import { type FC } from 'react';
import { Search, Bell, Activity, Building2 } from 'lucide-react';

interface DiaRiskHeaderProps {
  searchQuery: string;
  onSearchChange: (query: string) => void;
  doctorName?: string;
  doctorTitle?: string;
  onSwitchToEnterprise?: () => void;
}

export const DiaRiskHeader: FC<DiaRiskHeaderProps> = ({
  searchQuery,
  onSearchChange,
  doctorName = 'Dr. Priya Sharma',
  doctorTitle = 'Endocrinologist',
  onSwitchToEnterprise,
}) => {
  return (
    <header className="bg-slate-900 text-white px-4 py-2.5 flex items-center justify-between border-b border-slate-800 shadow-md sticky top-0 z-40">
      {/* Brand & Subtitle */}
      <div className="flex items-center gap-3">
        <div className="w-9 h-9 rounded-lg bg-gradient-to-tr from-blue-600 to-indigo-500 flex items-center justify-center shadow-sm">
          <Activity className="w-5 h-5 text-white" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <h1 className="text-base font-bold tracking-tight text-white flex items-center gap-1.5">
              <span>DiaRisk AI</span>
              <span className="text-[10px] uppercase font-bold tracking-wider px-1.5 py-0.5 rounded bg-blue-500/20 text-blue-300 border border-blue-400/30">
                Clinical v2.0
              </span>
            </h1>
          </div>
          <p className="text-[11px] text-slate-400 font-medium">Medication-Aware Diabetes Risk Monitoring</p>
        </div>
      </div>

      {/* Center: Search Patient Input */}
      <div className="flex-1 max-w-md mx-6">
        <div className="relative">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => onSearchChange(e.target.value)}
            placeholder="Search patient (ID, name or mobile number)..."
            className="w-full pl-9 pr-4 py-1.5 text-xs bg-slate-800/90 text-slate-100 placeholder-slate-400 rounded-md border border-slate-700 focus:outline-none focus:ring-1 focus:ring-blue-500 focus:border-blue-500 transition-all"
          />
        </div>
      </div>

      {/* Right: Actions, Notification, Doctor Profile, & Enterprise Switcher */}
      <div className="flex items-center gap-3.5">
        {onSwitchToEnterprise && (
          <button
            onClick={onSwitchToEnterprise}
            className="hidden sm:flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-750 text-slate-300 hover:text-white border border-slate-700 transition-colors shadow-xs"
            title="Switch back to Enterprise EHR Console"
          >
            <Building2 className="w-3.5 h-3.5 text-slate-400" />
            <span>Enterprise Console</span>
          </button>
        )}

        {/* Notifications with badge 3 */}
        <div className="relative cursor-pointer p-1 rounded hover:bg-slate-800 text-slate-300 hover:text-white transition-colors">
          <Bell className="w-4 h-4" />
          <span className="absolute -top-0.5 -right-0.5 w-4 h-4 rounded-full bg-red-500 text-white text-[10px] font-bold flex items-center justify-center">
            3
          </span>
        </div>

        {/* Doctor Profile */}
        <div className="flex items-center gap-2 pl-2 border-l border-slate-800">
          <img
            src="https://images.unsplash.com/photo-1559839734-2b71ea197ec2?fit=crop&w=120&h=120&q=80"
            alt="Doctor"
            className="w-8 h-8 rounded-full border border-blue-400/40 object-cover"
          />
          <div className="hidden md:block text-left">
            <p className="text-xs font-semibold text-slate-100 leading-tight">{doctorName}</p>
            <p className="text-[10px] text-slate-400">{doctorTitle}</p>
          </div>
        </div>
      </div>
    </header>
  );
};
