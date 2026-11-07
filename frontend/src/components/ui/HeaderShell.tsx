import type { FC } from 'react';
import { Activity, Search, Building2, User } from 'lucide-react';
import { Button } from './Button';
import { Badge } from './Badge';

export interface HeaderShellProps {
  clinicName?: string;
  userName?: string;
  userRole?: string;
  onSearchClick?: () => void;
  'data-testid'?: string;
}

export const HeaderShell: FC<HeaderShellProps> = ({
  clinicName = 'Apollo Sugar Clinic (Mumbai)',
  userName = 'Dr. Rajesh Sharma, MD',
  userRole = 'ROLE_CLINICIAN_RMP',
  onSearchClick,
  'data-testid': testId = 'header-shell',
}) => {
  return (
    <header
      data-testid={testId}
      className="h-14 bg-surface-card border-b border-surface-border px-4 sm:px-6 flex items-center justify-between sticky top-0 z-30 select-none shadow-sm"
      role="banner"
    >
      {/* Brand & Clinic Identifier */}
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2 font-bold text-brand-primary text-base">
          <Activity className="w-5 h-5 text-brand-primary" aria-hidden="true" />
          <span>MIND-DM</span>
        </div>
        <div className="hidden sm:flex items-center gap-1.5 text-xs text-slate-500 border-l border-slate-200 pl-4">
          <Building2 className="w-3.5 h-3.5" aria-hidden="true" />
          <span className="font-medium text-slate-700">{clinicName}</span>
        </div>
      </div>

      {/* Global Search & Command Palette Trigger */}
      <div className="flex-1 max-w-md mx-4 hidden md:block">
        <Button
          variant="outline"
          size="sm"
          onClick={onSearchClick}
          data-testid="nav-search-btn"
          className="w-full justify-between text-slate-400 hover:text-slate-600 bg-slate-50 border-slate-200 font-normal"
        >
          <span className="flex items-center gap-2">
            <Search className="w-3.5 h-3.5" aria-hidden="true" />
            <span>Search patients by UHID, Name, or Mobile...</span>
          </span>
          <kbd className="hidden lg:inline-block border border-slate-300 rounded px-1.5 py-0.5 text-[10px] bg-white font-mono text-slate-500">
            ⌘K
          </kbd>
        </Button>
      </div>

      {/* User Session & Role Badge */}
      <div className="flex items-center gap-3">
        <div className="text-right hidden sm:block">
          <p className="text-xs font-medium text-slate-900 leading-tight">{userName}</p>
          <div className="flex items-center justify-end gap-1 mt-0.5">
            <Badge variant="info" size="sm">
              {userRole.replace('ROLE_', '')}
            </Badge>
          </div>
        </div>
        <div className="w-8 h-8 rounded-full bg-slate-100 border border-slate-200 flex items-center justify-center text-slate-600">
          <User className="w-4 h-4" aria-hidden="true" />
        </div>
      </div>
    </header>
  );
};
