import { type FC } from 'react';
import type { PatientProfile } from './types';
import { User, Calendar, Scale, Droplet } from 'lucide-react';

interface PatientHeaderCardProps {
  profile: PatientProfile;
}

export const PatientHeaderCard: FC<PatientHeaderCardProps> = ({ profile }) => {
  return (
    <div className="bg-white rounded-lg border border-slate-200/90 shadow-xs px-4 py-3 flex flex-wrap items-center justify-between gap-4">
      {/* Patient Avatar & Primary Identity */}
      <div className="flex items-center gap-3">
        <div className="relative">
          <img
            src={profile.avatarUrl}
            alt={profile.name}
            className="w-12 h-12 rounded-full object-cover border-2 border-slate-200 shadow-xs"
          />
          <span className="absolute bottom-0 right-0 w-3.5 h-3.5 bg-emerald-500 border-2 border-white rounded-full" />
        </div>
        <div>
          <div className="flex items-center gap-2">
            <h2 className="text-base font-bold text-slate-900">{profile.name}</h2>
            <span className="text-[11px] font-mono font-medium text-slate-500 bg-slate-100 px-1.5 py-0.5 rounded">
              ID: {profile.uhid}
            </span>
          </div>
          <p className="text-xs text-slate-500">
            Age: <span className="font-semibold text-slate-700">{profile.age} years</span> • Gender:{' '}
            <span className="font-semibold text-slate-700">{profile.gender}</span>
          </p>
        </div>
      </div>

      {/* Badges Bar (T2D Duration, BMI, Last HbA1c, Visit Schedule) */}
      <div className="flex flex-wrap items-center gap-3">
        {/* T2D Duration */}
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-blue-50/70 border border-blue-100">
          <div className="w-7 h-7 rounded-md bg-blue-100 text-blue-700 flex items-center justify-center">
            <User className="w-4 h-4" />
          </div>
          <div>
            <p className="text-[10px] uppercase font-semibold text-blue-700 tracking-wider">Type 2 Diabetes</p>
            <p className="text-xs font-bold text-slate-800">{profile.durationYears} years</p>
          </div>
        </div>

        {/* BMI */}
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-slate-50 border border-slate-200">
          <div className="w-7 h-7 rounded-md bg-amber-100 text-amber-700 flex items-center justify-center">
            <Scale className="w-4 h-4" />
          </div>
          <div>
            <p className="text-[10px] uppercase font-semibold text-slate-500 tracking-wider">BMI</p>
            <div className="flex items-center gap-1">
              <span className="text-xs font-bold text-slate-900">{profile.bmi} kg/m²</span>
              <span className="text-[10px] font-semibold text-amber-600">({profile.bmiCategory})</span>
            </div>
          </div>
        </div>

        {/* Last HbA1c */}
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-rose-50/80 border border-rose-100">
          <div className="w-7 h-7 rounded-md bg-rose-100 text-rose-700 flex items-center justify-center">
            <Droplet className="w-4 h-4" />
          </div>
          <div>
            <p className="text-[10px] uppercase font-semibold text-rose-700 tracking-wider">Last HbA1c</p>
            <div className="flex items-baseline gap-1.5">
              <span className="text-xs font-black text-rose-700 tabular-nums">{profile.lastHba1c}%</span>
              <span className="text-[10px] text-slate-500">({profile.lastHba1cDate})</span>
            </div>
          </div>
        </div>

        {/* Visit Dates */}
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-slate-50 border border-slate-200">
          <div className="w-7 h-7 rounded-md bg-indigo-100 text-indigo-700 flex items-center justify-center">
            <Calendar className="w-4 h-4" />
          </div>
          <div>
            <p className="text-[10px] uppercase font-semibold text-slate-500 tracking-wider">
              Last Visit: <span className="font-bold text-slate-800">{profile.lastVisitDate}</span>
            </p>
            <p className="text-[11px] font-semibold text-indigo-600">Next: {profile.nextVisitDate}</p>
          </div>
        </div>
      </div>
    </div>
  );
};
