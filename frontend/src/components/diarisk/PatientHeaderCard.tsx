import { type FC } from 'react';
import type { PatientProfile } from './types';
import { User, Calendar, Scale, Droplet, Users } from 'lucide-react';

interface PatientHeaderCardProps {
  profile: PatientProfile;
  onOpenDirectory?: () => void;
}

export const PatientHeaderCard: FC<PatientHeaderCardProps> = ({ profile, onOpenDirectory }) => {
  return (
    <div className="bg-white rounded-xl border border-slate-200/90 shadow-[0_1px_3px_rgba(0,0,0,0.03)] px-4 py-3 flex flex-wrap items-center justify-between gap-4">
      {/* Patient Avatar & Primary Identity */}
      <div className="flex items-center gap-3.5">
        <img
          src={profile.avatarUrl}
          alt={profile.name}
          className="w-12 h-12 rounded-full object-cover border border-slate-200 shadow-xs shrink-0"
        />
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-base font-bold text-slate-900 tracking-tight">{profile.name}</h2>
            <span className="text-[11px] font-mono text-slate-500 font-medium">
              ID: {profile.uhid}
            </span>
            {onOpenDirectory && (
              <button
                onClick={onOpenDirectory}
                className="text-[10px] font-bold text-blue-600 hover:text-blue-800 bg-blue-50 hover:bg-blue-100 border border-blue-200 px-2 py-0.5 rounded-full flex items-center gap-1 transition-colors cursor-pointer"
                title="Select another patient from the dataset directory"
              >
                <Users className="w-2.5 h-2.5" />
                <span>Switch Patient</span>
              </button>
            )}
          </div>
          <p className="text-xs text-slate-500">
            Age: <span className="font-semibold text-slate-700">{profile.age} years</span>
            <span className="mx-2 text-slate-300">|</span>
            <span className="font-semibold text-slate-700">{profile.gender}</span>
          </p>
        </div>
      </div>

      {/* 4 Clinical Metric Tiles (Exact Layout from MacBook Photo) */}
      <div className="flex flex-wrap items-center gap-2.5">
        {/* Type 2 Diabetes Duration */}
        <div className="flex items-center gap-2.5 px-3 py-1.5 rounded-lg bg-blue-50/60 border border-blue-100/80">
          <div className="w-7 h-7 rounded-md bg-blue-100 text-blue-700 flex items-center justify-center shrink-0">
            <User className="w-3.5 h-3.5" />
          </div>
          <div>
            <p className="text-[10px] uppercase font-semibold text-blue-700 tracking-wider">
              {profile.diagnosis}
            </p>
            <p className="text-xs font-bold text-slate-900">{profile.durationYears} years</p>
          </div>
        </div>

        {/* BMI */}
        <div className="flex items-center gap-2.5 px-3 py-1.5 rounded-lg bg-slate-50 border border-slate-200/80">
          <div className="w-7 h-7 rounded-md bg-slate-200 text-slate-700 flex items-center justify-center shrink-0">
            <Scale className="w-3.5 h-3.5" />
          </div>
          <div>
            <p className="text-[10px] uppercase font-semibold text-slate-500 tracking-wider">BMI</p>
            <div className="flex items-center gap-1">
              <span className="text-xs font-bold text-slate-900">{profile.bmi} kg/m²</span>
              <span className="text-[10px] font-semibold text-amber-700">({profile.bmiCategory})</span>
            </div>
          </div>
        </div>

        {/* Last HbA1c */}
        <div className="flex items-center gap-2.5 px-3 py-1.5 rounded-lg bg-cyan-50/70 border border-cyan-100/90">
          <div className="w-7 h-7 rounded-md bg-cyan-100 text-cyan-800 flex items-center justify-center shrink-0">
            <Droplet className="w-3.5 h-3.5" />
          </div>
          <div>
            <p className="text-[10px] uppercase font-semibold text-cyan-800 tracking-wider">Last HbA1c</p>
            <div className="flex items-baseline gap-1.5">
              <span className="text-xs font-bold text-slate-900 tabular-nums">{profile.lastHba1c}%</span>
              <span className="text-[10px] text-slate-500 font-normal">({profile.lastHba1cDate})</span>
            </div>
          </div>
        </div>

        {/* Last & Next Visit Dates */}
        <div className="flex items-center gap-2.5 px-3 py-1.5 rounded-lg bg-slate-50 border border-slate-200/80">
          <div className="w-7 h-7 rounded-md bg-slate-200 text-slate-700 flex items-center justify-center shrink-0">
            <Calendar className="w-3.5 h-3.5" />
          </div>
          <div>
            <p className="text-[10px] uppercase font-semibold text-slate-500 tracking-wider">
              Last Visit <span className="font-bold text-slate-800 normal-case">{profile.lastVisitDate}</span>
            </p>
            <p className="text-[10px] font-medium text-slate-600">
              Next: <span className="font-semibold text-slate-800">{profile.nextVisitDate}</span>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
