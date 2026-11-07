import type { FC } from 'react';
import { useState } from 'react';
import type { DuplicateCandidate } from '../../api/types';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { Card } from '../ui/Card';

interface DuplicateReviewModalProps {
  candidates: DuplicateCandidate[];
  onClose: () => void;
  onConfirmMerge: (sourceId: string, targetId: string, reason: string) => Promise<void>;
}

export const DuplicateReviewModal: FC<DuplicateReviewModalProps> = ({
  candidates,
  onClose,
  onConfirmMerge,
}) => {
  const [selectedCandidate] = useState<DuplicateCandidate | null>(
    candidates.length > 0 ? candidates[0] : null
  );
  const [reason, setReason] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleMerge = async () => {
    if (!selectedCandidate) return;
    if (!reason || reason.trim().length < 5) {
      setError('Please provide a clinical justification of at least 5 characters.');
      return;
    }
    setError(null);
    setIsSubmitting(true);
    try {
      // Merge candidate B into candidate A by default
      await onConfirmMerge(
        selectedCandidate.patient_b.id,
        selectedCandidate.patient_a.id,
        reason.trim()
      );
      onClose();
    } catch (err: unknown) {
      setError((err as Error).message || 'Failed to merge patient records.');
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 backdrop-blur-sm p-4"
      data-testid="duplicate-review-modal"
    >
      <div className="bg-white rounded-2xl shadow-2xl max-w-4xl w-full max-h-[90vh] flex flex-col overflow-hidden border border-slate-200">
        <div className="p-6 border-b border-slate-200 flex items-center justify-between bg-slate-50">
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-xl font-bold text-slate-900">Duplicate Candidate Resolution Queue</h2>
              <Badge variant="review" size="sm">
                Human Confirmation Required
              </Badge>
            </div>
            <p className="text-xs text-slate-500 mt-1">
              Inviolable Invariant: No silent patient merges. Clinical review required (BR-REG-005).
            </p>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-slate-600 text-lg font-bold p-1"
          >
            ✕
          </button>
        </div>

        <div className="p-6 overflow-y-auto flex-1 space-y-6">
          {candidates.length === 0 ? (
            <div className="text-center py-12 text-slate-500">
              No pending duplicate candidates in this clinic organization.
            </div>
          ) : (
            <>
              {selectedCandidate && (
                <div className="space-y-4">
                  <div className="flex items-center justify-between text-xs text-slate-500 bg-slate-100 p-2.5 rounded-lg">
                    <span>
                      Match Rule:{' '}
                      <strong className="font-semibold text-slate-700">
                        {selectedCandidate.match_type}
                      </strong>
                    </span>
                    <span>
                      Confidence Score:{' '}
                      <strong className="font-semibold text-slate-700 tabular-nums">
                        {(selectedCandidate.confidence_score * 100).toFixed(0)}%
                      </strong>
                    </span>
                  </div>

                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {/* Primary Candidate A */}
                    <Card className="p-4 border-2 border-brand-blue-500 bg-brand-blue-50/20">
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-xs font-bold text-brand-blue-700 uppercase">
                          Target Primary Record (Keep Active)
                        </span>
                        <Badge variant="stable" size="sm">
                          TARGET
                        </Badge>
                      </div>
                      <div className="space-y-1 text-sm">
                        <p className="font-bold text-slate-900 text-base">
                          {selectedCandidate.patient_a.full_name}
                        </p>
                        <p className="text-slate-600 text-xs">
                          UHID: <span className="font-mono font-semibold">{selectedCandidate.patient_a.uhid}</span>
                        </p>
                        <p className="text-slate-600 text-xs">
                          Sex / YOB: {selectedCandidate.patient_a.biological_sex} • {selectedCandidate.patient_a.year_of_birth}
                        </p>
                        <p className="text-slate-600 text-xs font-mono">
                          Phone: {selectedCandidate.patient_a.phone_masked}
                        </p>
                        <p className="text-slate-600 text-xs">
                          Diabetologist: {selectedCandidate.patient_a.primary_diabetologist}
                        </p>
                      </div>
                    </Card>

                    {/* Secondary Candidate B */}
                    <Card className="p-4 border-2 border-amber-400 bg-amber-50/20">
                      <div className="flex items-center justify-between mb-2">
                        <span className="text-xs font-bold text-amber-700 uppercase">
                          Source Record (To Be Merged)
                        </span>
                        <Badge variant="review" size="sm">
                          SOURCE
                        </Badge>
                      </div>
                      <div className="space-y-1 text-sm">
                        <p className="font-bold text-slate-900 text-base">
                          {selectedCandidate.patient_b.full_name}
                        </p>
                        <p className="text-slate-600 text-xs">
                          UHID: <span className="font-mono font-semibold">{selectedCandidate.patient_b.uhid}</span>
                        </p>
                        <p className="text-slate-600 text-xs">
                          Sex / YOB: {selectedCandidate.patient_b.biological_sex} • {selectedCandidate.patient_b.year_of_birth}
                        </p>
                        <p className="text-slate-600 text-xs font-mono">
                          Phone: {selectedCandidate.patient_b.phone_masked}
                        </p>
                        <p className="text-slate-600 text-xs">
                          Diabetologist: {selectedCandidate.patient_b.primary_diabetologist}
                        </p>
                      </div>
                    </Card>
                  </div>

                  <div className="space-y-2 pt-2">
                    <label className="block text-xs font-bold uppercase text-slate-600">
                      Mandatory Clinical Justification (Logged to Audit Ledger)
                    </label>
                    <textarea
                      rows={3}
                      value={reason}
                      onChange={(e) => setReason(e.target.value)}
                      placeholder="State clinical basis for merge (e.g. Verified Aadhaar card match during OPD consult)..."
                      className="w-full p-3 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-brand-blue-500"
                      data-testid="merge-reason-input"
                    />
                  </div>

                  {error && (
                    <div className="p-3 bg-red-50 border border-red-200 text-red-700 text-xs rounded-lg">
                      {error}
                    </div>
                  )}
                </div>
              )}
            </>
          )}
        </div>

        <div className="p-4 border-t border-slate-200 flex justify-end gap-3 bg-slate-50">
          <Button variant="outline" size="sm" onClick={onClose}>
            Cancel
          </Button>
          {candidates.length > 0 && (
            <Button
              variant="primary"
              size="sm"
              onClick={handleMerge}
              isLoading={isSubmitting}
              data-testid="confirm-merge-btn"
            >
              Confirm Patient Merge
            </Button>
          )}
        </div>
      </div>
    </div>
  );
};
