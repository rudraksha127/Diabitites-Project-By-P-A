import type { FC } from 'react';
import { useState } from 'react';
import type { Patient } from '../../api/types';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { Card } from '../ui/Card';

interface PatientDirectoryProps {
  patients: Patient[];
  onSelectPatient: (patientId: string) => void;
  onOpenDuplicateQueue?: () => void;
  pendingDuplicateCount?: number;
}

export const PatientDirectory: FC<PatientDirectoryProps> = ({
  patients,
  onSelectPatient,
  onOpenDuplicateQueue,
  pendingDuplicateCount = 0,
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState<'ALL' | 'ACTIVE' | 'MERGED'>('ALL');

  const filteredPatients = patients.filter((p) => {
    if (statusFilter !== 'ALL' && p.status !== statusFilter) return false;
    if (!searchTerm) return true;
    const term = searchTerm.toLowerCase();
    return (
      p.full_name.toLowerCase().includes(term) ||
      p.uhid.toLowerCase().includes(term) ||
      p.phone_masked.toLowerCase().includes(term) ||
      p.primary_diabetologist.toLowerCase().includes(term)
    );
  });

  return (
    <Card className="p-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
        <div>
          <h2 className="text-xl font-bold text-slate-900">Outpatient Patient Registry</h2>
          <p className="text-sm text-slate-500">
            Multi-tenant clinical directory with hashed phone indexing and duplicate detection
          </p>
        </div>

        <div className="flex items-center gap-3">
          {pendingDuplicateCount > 0 && onOpenDuplicateQueue && (
            <Button
              variant="outline"
              size="sm"
              onClick={onOpenDuplicateQueue}
              data-testid="duplicate-queue-btn"
              className="border-amber-300 bg-amber-50 text-amber-800 hover:bg-amber-100"
            >
              Duplicate Review ({pendingDuplicateCount})
            </Button>
          )}
        </div>
      </div>

      <div className="flex flex-col sm:flex-row gap-3 mb-6">
        <div className="relative flex-1">
          <input
            type="text"
            placeholder="Search by patient name, UHID, or masked phone..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            data-testid="patient-search-input"
            className="w-full px-4 py-2 border border-slate-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-brand-blue-500"
          />
        </div>
        <div className="flex gap-2">
          {(['ALL', 'ACTIVE', 'MERGED'] as const).map((status) => (
            <button
              key={status}
              onClick={() => setStatusFilter(status)}
              className={`px-3 py-1.5 text-xs font-semibold rounded-lg border transition-colors ${
                statusFilter === status
                  ? 'bg-slate-900 text-white border-slate-900'
                  : 'bg-white text-slate-600 border-slate-200 hover:bg-slate-50'
              }`}
            >
              {status}
            </button>
          ))}
        </div>
      </div>

      <div className="overflow-x-auto border border-slate-200 rounded-xl">
        <table className="w-full text-left text-sm text-slate-700">
          <thead className="bg-slate-50 border-b border-slate-200 text-xs font-bold uppercase text-slate-500 tracking-wider">
            <tr>
              <th className="py-3 px-4">UHID</th>
              <th className="py-3 px-4">Patient Name</th>
              <th className="py-3 px-4">Sex / YOB</th>
              <th className="py-3 px-4">Phone (Masked)</th>
              <th className="py-3 px-4">Primary Diabetologist</th>
              <th className="py-3 px-4">Status</th>
              <th className="py-3 px-4 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {filteredPatients.length === 0 ? (
              <tr>
                <td colSpan={7} className="text-center py-8 text-slate-400">
                  No patient records match the search filter.
                </td>
              </tr>
            ) : (
              filteredPatients.map((patient) => (
                <tr
                  key={patient.id}
                  className="hover:bg-slate-50/80 transition-colors cursor-pointer"
                  onClick={() => onSelectPatient(patient.id)}
                  data-testid={`patient-row-${patient.id}`}
                >
                  <td className="py-3.5 px-4 font-mono text-xs font-bold text-brand-blue-600 tabular-nums">
                    {patient.uhid}
                  </td>
                  <td className="py-3.5 px-4 font-medium text-slate-900">
                    {patient.full_name}
                  </td>
                  <td className="py-3.5 px-4 text-xs text-slate-500 tabular-nums">
                    {patient.biological_sex} • {patient.year_of_birth}
                  </td>
                  <td className="py-3.5 px-4 font-mono text-xs text-slate-600 tabular-nums">
                    {patient.phone_masked}
                  </td>
                  <td className="py-3.5 px-4 text-xs text-slate-600">
                    {patient.primary_diabetologist}
                  </td>
                  <td className="py-3.5 px-4">
                    <Badge
                      variant={
                        patient.status === 'ACTIVE'
                          ? 'stable'
                          : patient.status === 'MERGED'
                          ? 'review'
                          : 'neutral'
                      }
                      size="sm"
                    >
                      {patient.status}
                    </Badge>
                  </td>
                  <td className="py-3.5 px-4 text-right">
                    <Button
                      variant="ghost"
                      size="sm"
                      onClick={(e) => {
                        e.stopPropagation();
                        onSelectPatient(patient.id);
                      }}
                      data-testid={`view-timeline-${patient.id}`}
                    >
                      Timeline →
                    </Button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </Card>
  );
};
