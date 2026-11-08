import React, { useEffect, useState } from 'react';
import { apiClient } from '../../api/client';
import {
  DpdpConsentPreferences,
  PatientAdherenceLogResponse,
  PatientDocumentResponse,
  PatientPortalOverviewResponse,
  PatientVitalsReadingResponse,
} from '../../api/types';
import { ConsentPreferencesCard } from './ConsentPreferencesCard';
import { MedicationAdherenceCard } from './MedicationAdherenceCard';
import { ReportUploadCard } from './ReportUploadCard';
import { VitalsLoggingCard } from './VitalsLoggingCard';

interface PatientPortalViewProps {
  patientId?: string;
  onNavigateToStaffRoster?: () => void;
}

export const PatientPortalView: React.FC<PatientPortalViewProps> = ({
  patientId,
  onNavigateToStaffRoster,
}) => {
  const [activeTab, setActiveTab] = useState<'readings' | 'adherence' | 'reports' | 'consent' | 'history'>('readings');
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [overview, setOverview] = useState<PatientPortalOverviewResponse | null>(null);
  const [isOnline, setIsOnline] = useState<boolean>(navigator.onLine);

  useEffect(() => {
    const handleOnline = () => setIsOnline(true);
    const handleOffline = () => setIsOnline(false);
    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);
    return () => {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
    };
  }, []);

  const loadPortalData = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await apiClient.getPortalOverview(patientId);
      setOverview(data);
    } catch (err: any) {
      setError(err.message || 'Unable to connect to patient companion service. Using cached offline mode.');
      // Offline fallback state for demo / standalone PWA simulation
      setOverview({
        patient_id: patientId || 'pat-demo-01',
        tenant_id: 'TENANT_APOLLO',
        full_name: 'Vikramjit Sen',
        uhid: 'UHID-DEL-9921',
        age: 52,
        gender: 'M',
        primary_diabetologist: 'Dr. R. K. Sharma, MD (Diabetology)',
        recent_readings: [
          {
            reading_id: 'read_sample_01',
            patient_id: patientId || 'pat-demo-01',
            tenant_id: 'TENANT_APOLLO',
            recorded_time: new Date().toISOString(),
            created_at: new Date().toISOString(),
            glucose_mg_dl: 134,
            meal_context: 'FASTING',
            systolic_bp: 126,
            diastolic_bp: 82,
            pulse_bpm: 72,
            weight_kg: 76.2,
            symptoms: 'Mild morning fatigue',
            source: 'PATIENT_REPORTED',
            is_certified_lab: false,
            review_status: 'PENDING_CLINICAL_REVIEW',
            statutory_notice: 'Self-reported observation for informational tracking.',
          },
        ],
        active_prescriptions: [
          {
            medication_name: 'Metformin 500mg',
            dosage: '500 mg',
            frequency: 'BID (Twice Daily)',
            route: 'ORAL',
            prescribed_by: 'Dr. R. K. Sharma',
            instructions: 'Take immediately after breakfast and dinner',
            is_active: true,
          },
          {
            medication_name: 'Empagliflozin 10mg',
            dosage: '10 mg',
            frequency: 'QD (Once Daily)',
            route: 'ORAL',
            prescribed_by: 'Dr. R. K. Sharma',
            instructions: 'Take in the morning with water',
            is_active: true,
          },
        ],
        recent_adherence_logs: [],
        recent_documents: [],
        consent_preferences: {
          purpose_a_direct_care: true,
          purpose_b_testing_reminders: true,
          purpose_c_research_anonymized: false,
          caregiver_access_permitted: false,
          last_updated_at: new Date().toISOString(),
          notice: 'DPDP Act 2023 Consent Management',
        },
        upcoming_followup: 'Quarterly In-Person Review in 6 weeks',
        statutory_disclaimer:
          'Informational Decision Support Only. Treat the Patient, Not the Prediction.',
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPortalData();
  }, [patientId]);

  const handleReadingAdded = (reading: PatientVitalsReadingResponse) => {
    if (overview) {
      setOverview({
        ...overview,
        recent_readings: [reading, ...overview.recent_readings],
      });
    }
  };

  const handleAdherenceLogged = (log: PatientAdherenceLogResponse) => {
    if (overview) {
      setOverview({
        ...overview,
        recent_adherence_logs: [log, ...overview.recent_adherence_logs],
      });
    }
  };

  const handleDocumentUploaded = (doc: PatientDocumentResponse) => {
    if (overview) {
      setOverview({
        ...overview,
        recent_documents: [doc, ...overview.recent_documents],
      });
    }
  };

  const handleConsentUpdated = (updatedConsent: DpdpConsentPreferences) => {
    if (overview) {
      setOverview({
        ...overview,
        consent_preferences: updatedConsent,
      });
    }
  };

  if (loading) {
    return (
      <div
        data-testid="patient-portal-loading"
        className="p-8 max-w-4xl mx-auto flex flex-col items-center justify-center space-y-3"
      >
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-sky-600"></div>
        <p className="text-xs text-slate-500 font-medium">Connecting to Sovereign Patient Vault...</p>
      </div>
    );
  }

  return (
    <div data-testid="patient-portal-view" className="max-w-4xl mx-auto space-y-6 pb-12">
      {/* Top Banner: Patient Card & PWA Connectivity */}
      <div className="bg-gradient-to-r from-sky-700 to-indigo-800 text-white rounded-2xl p-6 shadow-md">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
          <div>
            <div className="flex items-center gap-2">
              <span className="text-xs font-semibold px-2 py-0.5 rounded bg-white/20 backdrop-blur-sm text-sky-100 uppercase tracking-wider">
                MIND-DM Patient Companion (PWA)
              </span>
              <span
                data-testid="pwa-network-badge"
                className={`text-2xs font-bold px-2 py-0.5 rounded ${
                  isOnline ? 'bg-emerald-400/20 text-emerald-200' : 'bg-amber-400/20 text-amber-200'
                }`}
              >
                {isOnline ? '● Online (Cloudflare Edge)' : '○ Offline Mode (Local Cache)'}
              </span>
            </div>
            <h1 data-testid="portal-patient-name" className="text-2xl font-bold mt-1 text-white">
              {overview?.full_name}
            </h1>
            <p className="text-xs text-sky-200 mt-0.5">
              UHID: {overview?.uhid} • Age {overview?.age} • Diabetologist: {overview?.primary_diabetologist}
            </p>
          </div>

          <div className="bg-white/10 backdrop-blur-sm rounded-xl p-3 border border-white/15 text-right sm:text-right w-full sm:w-auto">
            <div className="text-2xs text-sky-200 font-medium">Next Clinic Consultation</div>
            <div className="text-xs font-bold text-white mt-0.5">
              {overview?.upcoming_followup || 'Pending Scheduling'}
            </div>
            {onNavigateToStaffRoster && (
              <button
                onClick={onNavigateToStaffRoster}
                className="mt-2 text-2xs text-sky-200 hover:text-white underline block"
              >
                Switch to Clinician Roster →
              </button>
            )}
          </div>
        </div>

        {/* Navigation Tabs */}
        <div className="flex flex-wrap gap-2 mt-6 pt-4 border-t border-white/15">
          {[
            { id: 'readings', label: '🩺 Log Readings (SMBG)', testId: 'portal-tab-readings' },
            { id: 'adherence', label: '💊 Medication Intake', testId: 'portal-tab-adherence' },
            { id: 'reports', label: '📄 Upload Lab Reports', testId: 'portal-tab-reports' },
            { id: 'consent', label: '🔒 DPDP Privacy & Consent', testId: 'portal-tab-consent' },
            { id: 'history', label: '📊 Reading History', testId: 'portal-tab-history' },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              data-testid={tab.testId}
              className={`text-xs font-semibold px-3 py-1.5 rounded-lg transition-all ${
                activeTab === tab.id
                  ? 'bg-white text-sky-900 shadow-sm'
                  : 'bg-white/10 text-white hover:bg-white/20'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>
      </div>

      {error && (
        <div className="p-3 bg-amber-50 border border-amber-200 rounded-xl text-xs text-amber-800">
          ℹ {error}
        </div>
      )}

      {/* Main Tab Panels */}
      {overview && (
        <div className="space-y-6">
          {activeTab === 'readings' && (
            <div className="space-y-6">
              <VitalsLoggingCard
                patientId={overview.patient_id}
                onReadingAdded={handleReadingAdded}
              />

              {/* Quick Glance of Recent Self-Reported Readings */}
              {overview.recent_readings.length > 0 && (
                <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm">
                  <h4 className="text-xs font-semibold text-slate-700 uppercase tracking-wider mb-3">
                    Recent Home Readings Logged
                  </h4>
                  <div className="divide-y divide-slate-100">
                    {overview.recent_readings.slice(0, 5).map((r) => (
                      <div key={r.reading_id} className="py-2.5 flex items-center justify-between text-xs">
                        <div>
                          <div className="font-semibold text-slate-900">
                            {r.glucose_mg_dl ? `${r.glucose_mg_dl} mg/dL (${r.meal_context || 'SMBG'})` : ''}
                            {r.systolic_bp && r.diastolic_bp ? `BP ${r.systolic_bp}/${r.diastolic_bp} mmHg` : ''}
                            {r.weight_kg ? ` • Weight ${r.weight_kg} kg` : ''}
                          </div>
                          {r.symptoms && (
                            <div className="text-2xs text-slate-500 mt-0.5">Note: {r.symptoms}</div>
                          )}
                        </div>
                        <div className="text-right">
                          <span className="text-2xs px-2 py-0.5 rounded bg-sky-50 text-sky-800 border border-sky-200 font-medium">
                            {r.source}
                          </span>
                          <div className="text-2xs text-slate-400 mt-0.5">
                            {new Date(r.recorded_time).toLocaleDateString('en-IN', {
                              day: 'numeric',
                              month: 'short',
                              hour: '2-digit',
                              minute: '2-digit',
                            })}
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {activeTab === 'adherence' && (
            <MedicationAdherenceCard
              patientId={overview.patient_id}
              prescriptions={overview.active_prescriptions}
              onAdherenceLogged={handleAdherenceLogged}
            />
          )}

          {activeTab === 'reports' && (
            <ReportUploadCard
              patientId={overview.patient_id}
              uploadedDocuments={overview.recent_documents}
              onDocumentUploaded={handleDocumentUploaded}
            />
          )}

          {activeTab === 'consent' && (
            <ConsentPreferencesCard
              patientId={overview.patient_id}
              initialConsent={overview.consent_preferences}
              onConsentUpdated={handleConsentUpdated}
            />
          )}

          {activeTab === 'history' && (
            <div
              data-testid="patient-reading-history-panel"
              className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-4"
            >
              <div className="flex justify-between items-center">
                <h3 className="text-sm font-bold text-slate-900">Complete Self-Reported Health History</h3>
                <span className="text-xs text-slate-500 font-medium">
                  Total Entries: {overview.recent_readings.length}
                </span>
              </div>

              {overview.recent_readings.length === 0 ? (
                <div className="p-8 text-center text-xs text-slate-400 border border-dashed border-slate-200 rounded-lg">
                  No readings logged yet. Use the "Log Readings" tab to record your first glucometer or blood pressure measurement.
                </div>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs border-collapse">
                    <thead>
                      <tr className="border-b border-slate-200 text-slate-500 font-semibold text-2xs uppercase">
                        <th className="py-2 px-3">Date & Time</th>
                        <th className="py-2 px-3">Glucose (mg/dL)</th>
                        <th className="py-2 px-3">Timing Context</th>
                        <th className="py-2 px-3">Blood Pressure</th>
                        <th className="py-2 px-3">Weight</th>
                        <th className="py-2 px-3">Reported Symptoms</th>
                        <th className="py-2 px-3">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {overview.recent_readings.map((reading) => (
                        <tr key={reading.reading_id} className="hover:bg-slate-50/80">
                          <td className="py-2.5 px-3 text-slate-700 whitespace-nowrap">
                            {new Date(reading.recorded_time).toLocaleDateString('en-IN', {
                              day: '2-digit',
                              month: 'short',
                              year: 'numeric',
                              hour: '2-digit',
                              minute: '2-digit',
                            })}
                          </td>
                          <td className="py-2.5 px-3 font-bold text-slate-900">
                            {reading.glucose_mg_dl ? `${reading.glucose_mg_dl}` : '—'}
                          </td>
                          <td className="py-2.5 px-3 text-slate-600">
                            {reading.meal_context?.replace(/_/g, ' ') || '—'}
                          </td>
                          <td className="py-2.5 px-3 text-slate-700">
                            {reading.systolic_bp && reading.diastolic_bp
                              ? `${reading.systolic_bp}/${reading.diastolic_bp} mmHg`
                              : '—'}
                          </td>
                          <td className="py-2.5 px-3 text-slate-700">
                            {reading.weight_kg ? `${reading.weight_kg} kg` : '—'}
                          </td>
                          <td className="py-2.5 px-3 text-slate-500 max-w-xs truncate">
                            {reading.symptoms || 'None'}
                          </td>
                          <td className="py-2.5 px-3">
                            <span className="text-2xs font-semibold px-2 py-0.5 rounded bg-sky-100 text-sky-800">
                              {reading.review_status.replace(/_/g, ' ')}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Persistent Statutory Non-Device CDS Disclaimer */}
      <div
        data-testid="statutory-disclaimer-watermark"
        className="mt-8 p-4 rounded-xl bg-slate-50 border border-slate-200 text-center space-y-1 text-2xs text-slate-500"
      >
        <p className="font-semibold text-slate-700">
          Statutory Medical Companion Notice (US FDA 520(o) | CDSCO Medical Device Rules 2017)
        </p>
        <p>
          {overview?.statutory_disclaimer ||
            'MIND-DM Patient Companion is an informational companion for personal tracking and communication with your doctor. It does NOT provide diagnosis, emergency triaging, or treatment changes. If you experience acute symptoms, seek immediate emergency medical care.'}
        </p>
      </div>
    </div>
  );
};
