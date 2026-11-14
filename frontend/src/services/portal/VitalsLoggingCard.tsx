import React, { useState } from 'react';
import { apiClient } from '../../api/client';
import {
  GlucoseMealContext,
  PatientVitalsReadingCreate,
  PatientVitalsReadingResponse,
} from '../../api/types';

interface VitalsLoggingCardProps {
  patientId: string;
  onReadingAdded: (reading: PatientVitalsReadingResponse) => void;
}

const CAUSAL_REGEX = /\b(caused|causing|because|due to|led to|leads to)\b/i;

export const VitalsLoggingCard: React.FC<VitalsLoggingCardProps> = ({
  patientId,
  onReadingAdded,
}) => {
  const [glucose, setGlucose] = useState<string>('');
  const [mealContext, setMealContext] = useState<GlucoseMealContext>('FASTING');
  const [systolic, setSystolic] = useState<string>('');
  const [diastolic, setDiastolic] = useState<string>('');
  const [pulse, setPulse] = useState<string>('');
  const [weight, setWeight] = useState<string>('');
  const [symptoms, setSymptoms] = useState<string>('');

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const hasCausalViolation = symptoms ? CAUSAL_REGEX.test(symptoms) : false;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);

    if (hasCausalViolation) {
      setError(
        "Non-diagnostic language requirement: Please avoid causal words like 'caused', 'because', or 'due to'. Simply state the symptom (e.g. 'Headache in morning')."
      );
      return;
    }

    const glucoseVal = glucose ? parseFloat(glucose) : null;
    const sysVal = systolic ? parseInt(systolic, 10) : null;
    const diaVal = diastolic ? parseInt(diastolic, 10) : null;
    const pulseVal = pulse ? parseInt(pulse, 10) : null;
    const weightVal = weight ? parseFloat(weight) : null;

    if (!glucoseVal && !sysVal && !diaVal && !weightVal) {
      setError('Please enter at least one measurement (Blood Glucose, Blood Pressure, or Weight).');
      return;
    }

    if (glucoseVal !== null && (glucoseVal < 20 || glucoseVal > 800)) {
      setError('Blood glucose must be between 20 and 800 mg/dL.');
      return;
    }

    if (sysVal !== null && (sysVal < 50 || sysVal > 280)) {
      setError('Systolic BP must be between 50 and 280 mmHg.');
      return;
    }

    if (diaVal !== null && (diaVal < 30 || diaVal > 180)) {
      setError('Diastolic BP must be between 30 and 180 mmHg.');
      return;
    }

    const payload: PatientVitalsReadingCreate = {
      patient_id: patientId,
      glucose_mg_dl: glucoseVal,
      meal_context: glucoseVal ? mealContext : null,
      systolic_bp: sysVal,
      diastolic_bp: diaVal,
      pulse_bpm: pulseVal,
      weight_kg: weightVal,
      symptoms: symptoms.trim() || null,
    };

    setLoading(true);
    try {
      const res = await apiClient.recordPortalVitals(payload);
      setSuccess('Measurement logged successfully for your treating doctor to review.');
      setGlucose('');
      setSystolic('');
      setDiastolic('');
      setPulse('');
      setWeight('');
      setSymptoms('');
      onReadingAdded(res);
    } catch (err: any) {
      setError(err.message || 'Failed to submit reading. Please check network connection.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      data-testid="patient-vitals-logging-card"
      className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden"
    >
      <div className="bg-sky-50 px-5 py-3 border-b border-sky-100 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-xl">🩺</span>
          <div>
            <h3 className="text-sm font-semibold text-sky-950">Log Health Readings (SMBG & Vitals)</h3>
            <p className="text-xs text-sky-700">Record home glucose, blood pressure, or symptoms</p>
          </div>
        </div>
        <span
          data-testid="patient-reported-badge"
          className="text-2xs font-semibold px-2 py-0.5 rounded bg-sky-100 text-sky-800 border border-sky-200"
        >
          PATIENT REPORTED
        </span>
      </div>

      <form onSubmit={handleSubmit} className="p-5 space-y-4">
        {error && (
          <div
            data-testid="vitals-logging-error-banner"
            className="p-3 bg-rose-50 border border-rose-200 rounded-lg text-xs text-rose-800"
          >
            {error}
          </div>
        )}

        {success && (
          <div
            data-testid="vitals-logging-success-banner"
            className="p-3 bg-emerald-50 border border-emerald-200 rounded-lg text-xs text-emerald-800"
          >
            ✓ {success}
          </div>
        )}

        {/* Blood Glucose (SMBG) Section */}
        <div className="bg-slate-50 p-3.5 rounded-lg border border-slate-200/80">
          <label className="block text-xs font-semibold text-slate-700 mb-2">
            Capillary Blood Glucose (Glucometer)
          </label>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <div className="relative">
                <input
                  type="number"
                  step="0.1"
                  min="20"
                  max="800"
                  placeholder="e.g. 135"
                  value={glucose}
                  onChange={(e) => setGlucose(e.target.value)}
                  data-testid="portal-glucose-input"
                  className="w-full text-sm px-3 py-2 pr-16 bg-white border border-slate-300 rounded-md focus:ring-2 focus:ring-sky-500 focus:outline-none"
                />
                <span className="absolute right-3 top-2.5 text-xs text-slate-400 font-medium">mg/dL</span>
              </div>
            </div>
            <div>
              <select
                value={mealContext}
                onChange={(e) => setMealContext(e.target.value as GlucoseMealContext)}
                data-testid="portal-meal-context-select"
                className="w-full text-sm px-3 py-2 bg-white border border-slate-300 rounded-md focus:ring-2 focus:ring-sky-500 focus:outline-none"
              >
                <option value="FASTING">Fasting (Morning Before Food)</option>
                <option value="POST_PRANDIAL_2H">2h Post-Meal (After Breakfast/Lunch/Dinner)</option>
                <option value="PRE_MEAL">Pre-Meal (Before Lunch/Dinner)</option>
                <option value="BEDTIME">Bedtime</option>
                <option value="RANDOM">Random Time</option>
              </select>
            </div>
          </div>
        </div>

        {/* Blood Pressure & Pulse */}
        <div className="bg-slate-50 p-3.5 rounded-lg border border-slate-200/80">
          <label className="block text-xs font-semibold text-slate-700 mb-2">Blood Pressure & Pulse</label>
          <div className="grid grid-cols-3 gap-3">
            <div>
              <div className="relative">
                <input
                  type="number"
                  min="50"
                  max="280"
                  placeholder="Systolic"
                  value={systolic}
                  onChange={(e) => setSystolic(e.target.value)}
                  data-testid="portal-systolic-input"
                  className="w-full text-xs px-2.5 py-2 pr-12 bg-white border border-slate-300 rounded-md focus:ring-2 focus:ring-sky-500 focus:outline-none"
                />
                <span className="absolute right-2 top-2.5 text-2xs text-slate-400">mmHg</span>
              </div>
            </div>
            <div>
              <div className="relative">
                <input
                  type="number"
                  min="30"
                  max="180"
                  placeholder="Diastolic"
                  value={diastolic}
                  onChange={(e) => setDiastolic(e.target.value)}
                  data-testid="portal-diastolic-input"
                  className="w-full text-xs px-2.5 py-2 pr-12 bg-white border border-slate-300 rounded-md focus:ring-2 focus:ring-sky-500 focus:outline-none"
                />
                <span className="absolute right-2 top-2.5 text-2xs text-slate-400">mmHg</span>
              </div>
            </div>
            <div>
              <div className="relative">
                <input
                  type="number"
                  min="30"
                  max="220"
                  placeholder="Pulse"
                  value={pulse}
                  onChange={(e) => setPulse(e.target.value)}
                  data-testid="portal-pulse-input"
                  className="w-full text-xs px-2.5 py-2 pr-10 bg-white border border-slate-300 rounded-md focus:ring-2 focus:ring-sky-500 focus:outline-none"
                />
                <span className="absolute right-2 top-2.5 text-2xs text-slate-400">bpm</span>
              </div>
            </div>
          </div>
        </div>

        {/* Body Weight */}
        <div>
          <label className="block text-xs font-semibold text-slate-700 mb-1">Body Weight (Optional)</label>
          <div className="relative max-w-xs">
            <input
              type="number"
              step="0.1"
              min="20"
              max="300"
              placeholder="e.g. 74.5"
              value={weight}
              onChange={(e) => setWeight(e.target.value)}
              data-testid="portal-weight-input"
              className="w-full text-xs px-3 py-2 pr-12 bg-white border border-slate-300 rounded-md focus:ring-2 focus:ring-sky-500 focus:outline-none"
            />
            <span className="absolute right-3 top-2.5 text-xs text-slate-400 font-medium">kg</span>
          </div>
        </div>

        {/* Symptoms / Notes */}
        <div>
          <div className="flex justify-between items-center mb-1">
            <label className="text-xs font-semibold text-slate-700">Symptoms or Physical Sensations</label>
            <span className="text-2xs text-slate-400">Non-causal observations only</span>
          </div>
          <textarea
            rows={2}
            placeholder="e.g. Mild headache in the morning, tingling in feet after walking..."
            value={symptoms}
            onChange={(e) => setSymptoms(e.target.value)}
            data-testid="portal-symptoms-input"
            className={`w-full text-xs px-3 py-2 bg-white border rounded-md focus:outline-none focus:ring-2 ${
              hasCausalViolation
                ? 'border-rose-400 focus:ring-rose-400 bg-rose-50/30'
                : 'border-slate-300 focus:ring-sky-500'
            }`}
          />
          {hasCausalViolation && (
            <p className="mt-1 text-2xs text-rose-600 font-medium">
              ⚠ Avoid causal phrasing (caused, because, due to, led to). Describe the physical sensation directly.
            </p>
          )}
        </div>

        <button
          type="submit"
          disabled={loading || hasCausalViolation}
          data-testid="portal-submit-vitals-btn"
          className="w-full py-2.5 px-4 bg-sky-600 hover:bg-sky-700 disabled:bg-slate-300 text-white font-medium text-xs rounded-lg transition-colors shadow-sm flex items-center justify-center gap-2"
        >
          {loading ? 'Submitting Reading...' : 'Save & Submit to Doctor'}
        </button>

        <p className="text-2xs text-slate-400 text-center">
          Notice: Submitted values are recorded with source label [PATIENT REPORTED] and do not replace laboratory blood draws.
        </p>
      </form>
    </div>
  );
};
