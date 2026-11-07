import React, { useState } from 'react';
import type { FieldMappingConfig, ImportJob, ImportPreview, QuarantinedRecord } from '../../api/types';
import { apiClient } from '../../api/client';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { Card } from '../ui/Card';
import {
  Upload,
  CheckCircle2,
  AlertTriangle,
  ArrowRight,
  RefreshCw,
  X,
  FileSpreadsheet,
  Download,
} from 'lucide-react';

interface MedicationImportWizardProps {
  onClose: () => void;
  onImportComplete?: (job: ImportJob) => void;
}

export const MedicationImportWizard: React.FC<MedicationImportWizardProps> = ({
  onClose,
  onImportComplete,
}) => {
  const [currentStep, setCurrentStep] = useState<1 | 2 | 3 | 4>(1);
  const [csvText, setCsvText] = useState<string>('');
  const [filename, setFilename] = useState<string>('clinic_medications.csv');
  const [isLoading, setIsLoading] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Preview & Mapping State
  const [previewData, setPreviewData] = useState<ImportPreview | null>(null);
  const [mapping, setMapping] = useState<FieldMappingConfig>({
    patient_id_column: 'patient_id',
    medication_name_column: 'medication_name',
    event_type_column: 'event_type',
    effective_date_column: 'effective_date',
    dose_column: 'dose',
    dose_unit_column: 'dose_unit',
    frequency_column: 'frequency',
    route_column: 'route',
    source_system_column: 'source_system',
  });

  // Completed Job State
  const [completedJob, setCompletedJob] = useState<ImportJob | null>(null);
  const [reconcilingId, setReconcilingId] = useState<string | null>(null);
  const [resolutionNote, setResolutionNote] = useState<string>('');

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setFilename(file.name);
    const reader = new FileReader();
    reader.onload = (event) => {
      const content = event.target?.result as string;
      setCsvText(content);
    };
    reader.readAsText(file);
  };

  const handleLoadSampleTemplate = () => {
    const sample =
      'patient_id,medication_name,brand_name,event_type,effective_date,dose,dose_unit,frequency,route,source_system\n' +
      'PAT-001,Metformin,Glycomet,PRESCRIPTION_ORDER,2026-01-15T09:30:00Z,500,mg,BID,ORAL,OUTPATIENT_EHR\n' +
      'PAT-001,Glimepiride,Amaryl,REGIMEN_START,2026-01-15T09:30:00Z,1,mg,QD,ORAL,OUTPATIENT_EHR\n' +
      'PAT-001,Metformin,Glycomet,DISPENSING,2026-01-15T11:00:00Z,500,mg,BID,ORAL,COMMUNITY_PHARMACY\n' +
      'PAT-002,Empagliflozin,Jardiance,PRESCRIPTION_ORDER,2026-02-10T14:15:00Z,10,mg,QD,ORAL,OUTPATIENT_EHR\n' +
      ',UnknownDrug,Order,2026-02-10T14:15:00Z,10,mg,QD,ORAL,OUTPATIENT_EHR\n'; // intentional error row for quarantine demo
    setCsvText(sample);
    setFilename('sample_medications.csv');
  };

  const handlePreview = async () => {
    if (!csvText.trim()) {
      setErrorMsg('Please upload a CSV file or paste CSV content.');
      return;
    }
    setIsLoading(true);
    setErrorMsg(null);
    try {
      const preview = await apiClient.previewMedicationImport(csvText, filename, mapping);
      setPreviewData(preview);
      if (preview.suggested_mapping) {
        setMapping(preview.suggested_mapping);
      }
      setCurrentStep(2);
    } catch (err: any) {
      setErrorMsg(err.message || 'Failed to preview CSV content.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleConfirmMapping = () => {
    setCurrentStep(3);
  };

  const handleExecuteImport = async () => {
    setIsLoading(true);
    setErrorMsg(null);
    try {
      const job = await apiClient.executeMedicationImport(csvText, filename, undefined, mapping);
      setCompletedJob(job);
      setCurrentStep(4);
      if (onImportComplete) {
        onImportComplete(job);
      }
    } catch (err: any) {
      setErrorMsg(err.message || 'Import execution failed.');
    } finally {
      setIsLoading(false);
    }
  };

  const handleReconcileRow = async (quarantine: QuarantinedRecord, action: 'RECONCILE' | 'DISMISS') => {
    if (!resolutionNote.trim()) {
      alert('Please provide a clinical or administrative resolution justification note.');
      return;
    }
    setIsLoading(true);
    try {
      const correctedEvent =
        action === 'RECONCILE'
          ? {
              patient_id: quarantine.patient_identifier || 'PAT-RECONCILED',
              medication_name: quarantine.raw_payload['medication_name'] || 'Metformin',
              event_type: 'PRESCRIPTION_ORDER',
              effective_time: new Date().toISOString(),
              dose: 500,
              dose_unit: 'mg',
              source_system: 'MANUAL_RECONCILIATION',
            }
          : undefined;

      await apiClient.reconcileQuarantineRecord(
        quarantine.quarantine_id,
        action,
        resolutionNote,
        correctedEvent
      );

      // Refresh job details
      if (completedJob) {
        const updated = await apiClient.getImportJob(completedJob.job_id);
        setCompletedJob(updated);
      }
      setReconcilingId(null);
      setResolutionNote('');
    } catch (err: any) {
      alert(err.message || 'Failed to reconcile quarantine row.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 bg-slate-900/60 backdrop-blur-sm flex items-center justify-center p-4"
      data-testid="medication-import-wizard"
    >
      <Card className="w-full max-w-4xl max-h-[90vh] flex flex-col bg-white shadow-2xl border-slate-300 overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-slate-200 bg-slate-50">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-indigo-100 text-indigo-700 rounded-lg">
              <FileSpreadsheet className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-base font-bold text-slate-900">
                Controlled Medication Batch Import Wizard
              </h2>
              <p className="text-xs text-slate-500">
                Deterministic deduplication, evidence taxonomy alignment, and zero-silent-drop quarantine
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-slate-600 p-1 rounded-md"
            aria-label="Close"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Step Progression Bar */}
        <div className="flex border-b border-slate-200 bg-slate-100/70 text-xs font-medium">
          <div
            className={`flex-1 py-2 text-center border-r border-slate-200 ${
              currentStep === 1 ? 'bg-white text-indigo-600 font-bold border-b-2 border-b-indigo-600' : 'text-slate-500'
            }`}
          >
            1. Select & Input CSV
          </div>
          <div
            className={`flex-1 py-2 text-center border-r border-slate-200 ${
              currentStep === 2 ? 'bg-white text-indigo-600 font-bold border-b-2 border-b-indigo-600' : 'text-slate-500'
            }`}
          >
            2. Field Mapping
          </div>
          <div
            className={`flex-1 py-2 text-center border-r border-slate-200 ${
              currentStep === 3 ? 'bg-white text-indigo-600 font-bold border-b-2 border-b-indigo-600' : 'text-slate-500'
            }`}
          >
            3. Validation Preview
          </div>
          <div
            className={`flex-1 py-2 text-center ${
              currentStep === 4 ? 'bg-white text-indigo-600 font-bold border-b-2 border-b-indigo-600' : 'text-slate-500'
            }`}
          >
            4. Execution & Quarantine
          </div>
        </div>

        {/* Body Content */}
        <div className="p-5 flex-1 overflow-y-auto space-y-4">
          {errorMsg && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-md text-xs text-red-700 flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 shrink-0 text-red-600" />
              <span>{errorMsg}</span>
            </div>
          )}

          {/* STEP 1: Upload or Paste CSV */}
          {currentStep === 1 && (
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-xs font-semibold text-slate-700">Source CSV File / Raw Text</span>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={handleLoadSampleTemplate}
                    className="text-xs text-indigo-600 hover:text-indigo-800 underline font-medium"
                  >
                    Load Sample CSV
                  </button>
                  <a
                    href="/api/v1/medications/template"
                    download="mind_dm_medication_import_template.csv"
                    className="inline-flex items-center gap-1 text-xs text-slate-600 hover:text-slate-900 border border-slate-300 rounded px-2 py-1 bg-white"
                  >
                    <Download className="w-3 h-3" /> Download Template
                  </a>
                </div>
              </div>

              <div className="border-2 border-dashed border-slate-300 rounded-lg p-6 text-center hover:border-indigo-400 transition-colors bg-slate-50/50">
                <Upload className="w-8 h-8 text-slate-400 mx-auto mb-2" />
                <label className="cursor-pointer text-xs font-medium text-indigo-600 hover:text-indigo-800">
                  <span>Browse local CSV file</span>
                  <input
                    type="file"
                    accept=".csv,text/csv"
                    onChange={handleFileUpload}
                    className="sr-only"
                  />
                </label>
                <p className="text-[11px] text-slate-400 mt-1">Or paste plain CSV text below</p>
              </div>

              <div>
                <label className="block text-xs font-medium text-slate-700 mb-1">
                  Raw CSV Content:
                </label>
                <textarea
                  value={csvText}
                  onChange={(e) => setCsvText(e.target.value)}
                  rows={8}
                  placeholder="patient_id,medication_name,event_type,effective_date,dose,dose_unit..."
                  className="w-full text-xs font-mono p-3 border border-slate-300 rounded-md focus:outline-none focus:ring-1 focus:ring-indigo-500"
                />
              </div>
            </div>
          )}

          {/* STEP 2: Field Mapping */}
          {currentStep === 2 && previewData && (
            <div className="space-y-4">
              <div className="bg-indigo-50 border border-indigo-200 rounded p-3 text-xs text-indigo-900 flex items-center justify-between">
                <span>
                  Detected <strong>{previewData.detected_columns.length}</strong> columns in file. Please verify or adjust field bindings.
                </span>
                <span className="font-mono text-[11px]">Hash: {previewData.file_hash_sha256.slice(0, 10)}...</span>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
                {Object.entries({
                  'Patient ID (Required)': 'patient_id_column',
                  'Medication Name (Required)': 'medication_name_column',
                  'Event Type / Action (Required)': 'event_type_column',
                  'Effective Date (Required)': 'effective_date_column',
                  'Dose Amount': 'dose_column',
                  'Dose Unit': 'dose_unit_column',
                  'Frequency': 'frequency_column',
                  'Route': 'route_column',
                  'Source System': 'source_system_column',
                }).map(([label, fieldKey]) => (
                  <div key={fieldKey} className="p-2 border border-slate-200 rounded bg-slate-50">
                    <label className="block font-medium text-slate-700 mb-1">{label}</label>
                    <select
                      value={(mapping as any)[fieldKey] || ''}
                      onChange={(e) => setMapping({ ...mapping, [fieldKey]: e.target.value })}
                      className="w-full text-xs p-1.5 border border-slate-300 rounded bg-white"
                    >
                      <option value="">-- None / Default --</option>
                      {previewData.detected_columns.map((col) => (
                        <option key={col} value={col}>
                          {col}
                        </option>
                      ))}
                    </select>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* STEP 3: Validation Preview */}
          {currentStep === 3 && previewData && (
            <div className="space-y-4">
              {/* Stat Cards */}
              <div className="grid grid-cols-4 gap-3">
                <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg text-center">
                  <div className="text-xl font-bold text-slate-800">{previewData.total_rows_detected}</div>
                  <div className="text-[11px] text-slate-500 font-medium">Total Detected</div>
                </div>
                <div className="p-3 bg-emerald-50 border border-emerald-200 rounded-lg text-center">
                  <div className="text-xl font-bold text-emerald-700">{previewData.valid_rows_count}</div>
                  <div className="text-[11px] text-emerald-600 font-medium">Valid Ready</div>
                </div>
                <div className="p-3 bg-amber-50 border border-amber-200 rounded-lg text-center">
                  <div className="text-xl font-bold text-amber-700">{previewData.duplicate_rows_count}</div>
                  <div className="text-[11px] text-amber-600 font-medium">Duplicates (Skip)</div>
                </div>
                <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-center">
                  <div className="text-xl font-bold text-red-700">{previewData.quarantine_rows_count}</div>
                  <div className="text-[11px] text-red-600 font-medium">Quarantined (Review)</div>
                </div>
              </div>

              {/* Sample Valid Rows */}
              <div>
                <h3 className="text-xs font-semibold text-slate-800 mb-2">Sample Valid Ingestion Rows:</h3>
                <div className="border border-slate-200 rounded overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-slate-50 border-b border-slate-200 text-slate-600">
                      <tr>
                        <th className="py-2 px-3">Patient ID</th>
                        <th className="py-2 px-3">Medication</th>
                        <th className="py-2 px-3">Event Type</th>
                        <th className="py-2 px-3">Effective Date</th>
                        <th className="py-2 px-3">Dose</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-100">
                      {previewData.sample_valid_rows.map((r, i) => (
                        <tr key={i} className="hover:bg-slate-50">
                          <td className="py-2 px-3 font-mono font-medium">{r.patient_id}</td>
                          <td className="py-2 px-3">{r.medication_name}</td>
                          <td className="py-2 px-3 font-semibold text-indigo-700">{r.event_type}</td>
                          <td className="py-2 px-3 font-mono text-slate-500">{String(r.effective_time).slice(0, 16)}</td>
                          <td className="py-2 px-3">{r.dose ? `${r.dose} ${r.dose_unit || 'mg'}` : '-'}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Sample Quarantine Rows */}
              {previewData.quarantine_rows_count > 0 && (
                <div>
                  <h3 className="text-xs font-semibold text-red-700 mb-2">
                    Quarantine Preview (Zero Silent Drops Invariant):
                  </h3>
                  <div className="space-y-2">
                    {previewData.sample_quarantine_rows.map((q, i) => (
                      <div
                        key={i}
                        className="p-2.5 bg-red-50 border border-red-200 rounded text-xs flex items-center justify-between"
                      >
                        <div>
                          <strong className="text-red-900 font-mono">Row {q.row_index}:</strong>{' '}
                          <span className="text-red-700">{q.error}</span>
                        </div>
                        <Badge variant="critical">{q.reason_code}</Badge>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {/* STEP 4: Execution Results & Quarantine Table */}
          {currentStep === 4 && completedJob && (
            <div className="space-y-4">
              <div className="p-4 bg-emerald-50 border border-emerald-200 rounded-lg flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <CheckCircle2 className="w-6 h-6 text-emerald-600" />
                  <div>
                    <h3 className="text-sm font-bold text-emerald-900">
                      Batch Ingestion Executed Successfully
                    </h3>
                    <p className="text-xs text-emerald-700 font-mono">
                      Job ID: {completedJob.job_id} • Status: {completedJob.status}
                    </p>
                  </div>
                </div>
                <div className="text-right text-xs">
                  <div>Imported: <strong className="text-emerald-800">{completedJob.imported_count}</strong></div>
                  <div>Duplicates Skipped: <strong className="text-amber-800">{completedJob.duplicate_count}</strong></div>
                  <div>Quarantined: <strong className="text-red-800">{completedJob.quarantined_count}</strong></div>
                </div>
              </div>

              {/* Quarantined Records Table */}
              {completedJob.quarantined_records && completedJob.quarantined_records.length > 0 && (
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <h3 className="text-xs font-bold text-slate-800">
                      Quarantined Records Requiring Reconciliation:
                    </h3>
                    <Badge variant="critical">
                      {completedJob.quarantined_records.filter((r) => r.status === 'PENDING_REVIEW').length} Pending
                    </Badge>
                  </div>

                  <div className="border border-slate-200 rounded-lg divide-y divide-slate-100 overflow-hidden">
                    {completedJob.quarantined_records.map((q) => (
                      <div key={q.quarantine_id} className="p-3 bg-white hover:bg-slate-50 transition-colors text-xs">
                        <div className="flex items-start justify-between gap-2">
                          <div>
                            <div className="flex items-center gap-2">
                              <Badge variant={q.status === 'RECONCILED' ? 'stable' : q.status === 'DISMISSED' ? 'neutral' : 'critical'}>
                                {q.status}
                              </Badge>
                              <span className="font-semibold text-slate-800">Row #{q.row_index}</span>
                              <span className="font-mono text-slate-400">ID: {q.quarantine_id}</span>
                            </div>
                            <div className="text-red-700 font-medium mt-1">
                              Reason: {q.reason_code} — {q.diagnostic_message}
                            </div>
                            <div className="text-[11px] text-slate-500 font-mono mt-1">
                              Payload: {JSON.stringify(q.raw_payload)}
                            </div>
                            {q.resolution_note && (
                              <div className="text-[11px] text-indigo-700 italic mt-1">
                                Note: {q.resolution_note} ({q.reconciled_by})
                              </div>
                            )}
                          </div>

                          {q.status === 'PENDING_REVIEW' && (
                            <div className="flex items-center gap-1.5 shrink-0">
                              <Button
                                size="sm"
                                variant="outline"
                                onClick={() => setReconcilingId(q.quarantine_id)}
                              >
                                Reconcile
                              </Button>
                            </div>
                          )}
                        </div>

                        {/* Inline Reconcile Form */}
                        {reconcilingId === q.quarantine_id && (
                          <div className="mt-3 p-3 bg-slate-50 border border-slate-200 rounded space-y-2">
                            <label className="block text-xs font-semibold text-slate-700">
                              Clinical Resolution Rationale:
                            </label>
                            <input
                              type="text"
                              value={resolutionNote}
                              onChange={(e) => setResolutionNote(e.target.value)}
                              placeholder="Clinical justification for correcting or dismissing..."
                              className="w-full text-xs p-1.5 border border-slate-300 rounded bg-white"
                            />
                            <div className="flex items-center justify-end gap-2 pt-1">
                              <Button
                                size="sm"
                                variant="ghost"
                                onClick={() => {
                                  setReconcilingId(null);
                                  setResolutionNote('');
                                }}
                              >
                                Cancel
                              </Button>
                              <Button
                                size="sm"
                                variant="secondary"
                                onClick={() => handleReconcileRow(q, 'DISMISS')}
                                isLoading={isLoading}
                              >
                                Dismiss Row
                              </Button>
                              <Button
                                size="sm"
                                variant="primary"
                                onClick={() => handleReconcileRow(q, 'RECONCILE')}
                                isLoading={isLoading}
                              >
                                Reconcile & Ingest
                              </Button>
                            </div>
                          </div>
                        )}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Footer Navigation Buttons */}
        <div className="p-4 border-t border-slate-200 bg-slate-50 flex items-center justify-between">
          <Button variant="ghost" size="sm" onClick={onClose}>
            Cancel / Close
          </Button>

          <div className="flex items-center gap-2">
            {currentStep === 1 && (
              <Button
                variant="primary"
                size="sm"
                onClick={handlePreview}
                isLoading={isLoading}
                className="gap-1.5"
              >
                <span>Preview & Map</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Button>
            )}
            {currentStep === 2 && (
              <>
                <Button variant="outline" size="sm" onClick={() => setCurrentStep(1)}>
                  Back
                </Button>
                <Button variant="primary" size="sm" onClick={handleConfirmMapping} className="gap-1.5">
                  <span>Confirm Mapping</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </Button>
              </>
            )}
            {currentStep === 3 && (
              <>
                <Button variant="outline" size="sm" onClick={() => setCurrentStep(2)}>
                  Back
                </Button>
                <Button
                  variant="primary"
                  size="sm"
                  onClick={handleExecuteImport}
                  isLoading={isLoading}
                  className="gap-1.5"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  <span>Execute Idempotent Import</span>
                </Button>
              </>
            )}
            {currentStep === 4 && (
              <Button variant="primary" size="sm" onClick={onClose}>
                Done
              </Button>
            )}
          </div>
        </div>
      </Card>
    </div>
  );
};
