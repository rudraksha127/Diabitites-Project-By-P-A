import React, { useState } from 'react';
import { apiClient } from '../../api/client';
import {
  DocumentType,
  PatientDocumentResponse,
  PatientDocumentUploadCreate,
} from '../../api/types';

interface ReportUploadCardProps {
  patientId: string;
  uploadedDocuments: PatientDocumentResponse[];
  onDocumentUploaded: (doc: PatientDocumentResponse) => void;
}

export const ReportUploadCard: React.FC<ReportUploadCardProps> = ({
  patientId,
  uploadedDocuments,
  onDocumentUploaded,
}) => {
  const [docName, setDocName] = useState<string>('');
  const [docType, setDocType] = useState<DocumentType>('LAB_REPORT_PDF');
  const [labDate, setLabDate] = useState<string>('');
  const [notes, setNotes] = useState<string>('');
  const [fileBase64, setFileBase64] = useState<string | null>(null);
  const [fileMime, setFileMime] = useState<string>('');
  const [fileSizeDisplay, setFileSizeDisplay] = useState<string>('');

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setError(null);
    const file = e.target.files?.[0];
    if (!file) return;

    if (file.size > 10 * 1024 * 1024) {
      setError('File size exceeds the 10 MB limit. Please upload a smaller document.');
      return;
    }

    const allowed = ['application/pdf', 'image/jpeg', 'image/png', 'image/webp'];
    if (!allowed.includes(file.type)) {
      setError('Only PDF documents and JPEG/PNG images are allowed.');
      return;
    }

    setDocName(file.name);
    setFileMime(file.type);
    setFileSizeDisplay(`${(file.size / 1024).toFixed(1)} KB`);

    const reader = new FileReader();
    reader.onload = () => {
      const result = reader.result as string;
      const base64Data = result.split(',')[1];
      setFileBase64(base64Data);
    };
    reader.onerror = () => {
      setError('Error reading file. Please try again.');
    };
    reader.readAsDataURL(file);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(null);

    if (!fileBase64) {
      setError('Please select a file to upload.');
      return;
    }

    const payload: PatientDocumentUploadCreate = {
      patient_id: patientId,
      document_name: docName || 'Patient_Uploaded_Report.pdf',
      document_type: docType,
      mime_type: fileMime,
      file_bytes_base64: fileBase64,
      lab_date: labDate || null,
      notes: notes.trim() || null,
    };

    setLoading(true);
    try {
      const res = await apiClient.uploadPortalDocument(payload);
      setSuccess(`Report '${res.document_name}' uploaded successfully. It is queued for your doctor to review.`);
      setDocName('');
      setFileBase64(null);
      setFileSizeDisplay('');
      setNotes('');
      onDocumentUploaded(res);
    } catch (err: any) {
      setError(err.message || 'Upload failed. Please check file format.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div
      data-testid="patient-report-upload-card"
      className="bg-white rounded-xl border border-slate-200 shadow-sm overflow-hidden"
    >
      <div className="bg-amber-50 px-5 py-3 border-b border-amber-100 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-xl">📄</span>
          <div>
            <h3 className="text-sm font-semibold text-amber-950">Upload Lab Reports & Diagnostics</h3>
            <p className="text-xs text-amber-700">Submit PDF lab slips, scans, or prescriptions</p>
          </div>
        </div>
        <span
          data-testid="cloud-sovereign-vault-badge"
          className="text-2xs font-semibold px-2 py-0.5 rounded bg-amber-100 text-amber-800 border border-amber-200"
        >
          SOVEREIGN VAULT (INDIA)
        </span>
      </div>

      <div className="p-5 space-y-5">
        <form onSubmit={handleSubmit} className="space-y-4">
          {error && (
            <div className="p-2.5 bg-rose-50 border border-rose-200 rounded text-xs text-rose-800">
              {error}
            </div>
          )}
          {success && (
            <div className="p-2.5 bg-emerald-50 border border-emerald-200 rounded text-xs text-emerald-800">
              ✓ {success}
            </div>
          )}

          {/* Drag & drop / file input */}
          <div className="border-2 border-dashed border-slate-300 rounded-lg p-5 text-center hover:bg-slate-50 transition-colors">
            <input
              type="file"
              id="report-file-input"
              accept=".pdf,.png,.jpg,.jpeg,.webp"
              onChange={handleFileChange}
              data-testid="portal-file-input"
              className="hidden"
            />
            <label htmlFor="report-file-input" className="cursor-pointer">
              <div className="text-2xl mb-1">📁</div>
              <div className="text-xs font-semibold text-sky-700 hover:text-sky-800">
                Click to browse report file
              </div>
              <div className="text-2xs text-slate-400 mt-1">
                Supported formats: PDF, JPEG, PNG (Maximum 10 MB)
              </div>
              {fileBase64 && (
                <div className="mt-2 text-xs font-bold text-slate-800 bg-sky-50 py-1 px-2 rounded inline-block">
                  Selected: {docName} ({fileSizeDisplay})
                </div>
              )}
            </label>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Document Category</label>
              <select
                value={docType}
                onChange={(e) => setDocType(e.target.value as DocumentType)}
                data-testid="portal-document-type-select"
                className="w-full text-xs px-3 py-2 bg-white border border-slate-300 rounded focus:ring-2 focus:ring-amber-500 focus:outline-none"
              >
                <option value="LAB_REPORT_PDF">Laboratory Report (HbA1c / Renal / Lipid)</option>
                <option value="PRESCRIPTION_SCAN">Doctor Prescription Scan</option>
                <option value="GLUCOSE_LOG_IMAGE">Home Glucose Chart Photo</option>
                <option value="OTHER_DOCUMENT">Other Medical Document</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Report Test Date</label>
              <input
                type="date"
                value={labDate}
                onChange={(e) => setLabDate(e.target.value)}
                data-testid="portal-lab-date-input"
                className="w-full text-xs px-3 py-2 bg-white border border-slate-300 rounded focus:ring-2 focus:ring-amber-500 focus:outline-none"
              />
            </div>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Notes for Clinician (Optional)</label>
            <input
              type="text"
              placeholder="e.g. Done at Dr. Lal PathLabs, fasting 10 hours"
              value={notes}
              onChange={(e) => setNotes(e.target.value)}
              data-testid="portal-document-notes-input"
              className="w-full text-xs px-3 py-2 bg-white border border-slate-300 rounded focus:ring-2 focus:ring-amber-500 focus:outline-none"
            />
          </div>

          <button
            type="submit"
            disabled={loading || !fileBase64}
            data-testid="portal-submit-upload-btn"
            className="w-full py-2.5 px-4 bg-amber-600 hover:bg-amber-700 disabled:bg-slate-300 text-white font-medium text-xs rounded-lg transition-colors shadow-sm"
          >
            {loading ? 'Securing & Uploading Document...' : 'Upload Report to Doctor Vault'}
          </button>
        </form>

        {/* Existing uploaded documents list */}
        {uploadedDocuments.length > 0 && (
          <div className="pt-4 border-t border-slate-100">
            <h4 className="text-xs font-semibold text-slate-700 uppercase tracking-wider mb-2">
              Uploaded Documents ({uploadedDocuments.length})
            </h4>
            <div className="space-y-2">
              {uploadedDocuments.map((doc) => (
                <div
                  key={doc.document_id}
                  className="p-3 bg-slate-50 border border-slate-200 rounded-lg flex items-center justify-between text-xs"
                >
                  <div>
                    <div className="font-semibold text-slate-900">{doc.document_name}</div>
                    <div className="text-2xs text-slate-500">
                      {doc.document_type} • {(doc.file_size_bytes / 1024).toFixed(1)} KB • SHA-256: {doc.sha256_checksum.substring(0, 10)}...
                    </div>
                  </div>
                  <span className="text-2xs font-semibold px-2 py-0.5 rounded bg-amber-100 text-amber-800 border border-amber-200">
                    {doc.review_status.replace(/_/g, ' ')}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
