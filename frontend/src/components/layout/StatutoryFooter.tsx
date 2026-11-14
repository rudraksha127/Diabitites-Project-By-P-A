import React from 'react';

export const StatutoryFooter: React.FC = () => {
  return (
    <footer className="bg-white border-t border-slate-200/90 py-3.5 px-6 text-center text-xs text-slate-500 font-medium">
      <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2">
        <span>
          <strong>Non-Device Clinical Decision Support</strong> (US FDA 520(o) / CDSCO Medical Device Rules 2017).
        </span>
        <span className="text-slate-400">
          Treat the Patient, Not the Prediction · All recommendations require Registered Medical Practitioner (RMP) judgment.
        </span>
      </div>
    </footer>
  );
};
