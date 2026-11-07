import type { FC } from 'react';
import type { PatientTimeline, TimelineEvent } from '../../api/types';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { Card } from '../ui/Card';

interface LongitudinalTimelineViewProps {
  timeline: PatientTimeline;
  onBack: () => void;
}

export const LongitudinalTimelineView: FC<LongitudinalTimelineViewProps> = ({
  timeline,
  onBack,
}) => {
  return (
    <div className="space-y-6" data-testid="longitudinal-timeline-view">
      {/* Header & Back Button */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-white p-6 rounded-2xl border border-slate-200">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-bold text-slate-900">{timeline.full_name}</h1>
            <Badge variant="info" size="sm">
              UHID: {timeline.uhid}
            </Badge>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Longitudinal Diabetes Health Record • Certified Laboratory & Clinical Event Provenance
          </p>
        </div>
        <Button variant="outline" size="sm" onClick={onBack}>
          ← Back to Directory
        </Button>
      </div>

      {/* Statutory Non-Device CDS Watermark */}
      <div
        className="p-3.5 bg-brand-blue-50/50 border border-brand-blue-200 rounded-xl text-xs text-brand-blue-900 flex items-start gap-2.5"
        data-testid="timeline-cds-watermark"
      >
        <span className="text-base leading-none">🛡️</span>
        <div>
          <strong className="font-semibold">Statutory Non-Device Clinical Decision Support:</strong>{' '}
          {timeline.disclaimer}
        </div>
      </div>

      {/* Timeline Event Feed */}
      <Card className="p-6">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-lg font-bold text-slate-900">Longitudinal Clinical Events</h2>
            <p className="text-xs text-slate-500">
              Ordered chronologically by biological observation draw time (effective_time)
            </p>
          </div>
          <span className="text-xs text-slate-400 font-mono tabular-nums">
            {timeline.total_events} certified events recorded
          </span>
        </div>

        {timeline.events.length === 0 ? (
          <div className="text-center py-12 text-slate-400">
            No historical timeline events recorded for this patient.
          </div>
        ) : (
          <div className="relative pl-6 space-y-6 before:absolute before:left-2 before:top-2 before:bottom-2 before:w-0.5 before:bg-slate-200">
            {timeline.events.map((event: TimelineEvent) => (
              <div
                key={event.event_id}
                className="relative bg-slate-50/70 border border-slate-200 rounded-xl p-4 transition-all hover:bg-white hover:shadow-sm"
                data-testid={`timeline-event-${event.event_id}`}
              >
                {/* Timeline node bullet */}
                <div className="absolute -left-[27px] top-4 w-3.5 h-3.5 rounded-full bg-brand-blue-600 ring-4 ring-white" />

                <div className="flex flex-col md:flex-row md:items-center justify-between gap-2 mb-3">
                  <div className="flex items-center gap-2">
                    <span className="font-bold text-slate-900 text-sm">
                      {event.observation_name}
                    </span>
                    <span className="text-[11px] font-mono bg-slate-200/80 px-2 py-0.5 rounded text-slate-700">
                      LOINC {event.observation_code}
                    </span>
                    {event.is_out_of_bounds && (
                      <Badge variant="critical" size="sm">
                        OUT OF BOUNDS
                      </Badge>
                    )}
                  </div>

                  <div className="flex items-center gap-2">
                    <Badge
                      variant={
                        event.freshness_status === 'CURRENT'
                          ? 'stable'
                          : event.freshness_status === 'MODERATE'
                          ? 'review'
                          : 'neutral'
                      }
                      size="sm"
                    >
                      {event.freshness_status} ({event.days_since_observation}d ago)
                    </Badge>
                  </div>
                </div>

                {/* Values Comparison */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mb-3 bg-white p-3 rounded-lg border border-slate-100">
                  <div>
                    <span className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">
                      Canonical Standardized Value
                    </span>
                    <p className="text-lg font-bold text-slate-900 font-mono tabular-nums">
                      {event.canonical_value} <span className="text-xs font-normal text-slate-500">{event.canonical_unit}</span>
                    </p>
                  </div>
                  <div>
                    <span className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">
                      Original Raw Source Value
                    </span>
                    <p className="text-sm font-medium text-slate-600 font-mono mt-0.5">
                      {event.raw_value} {event.raw_unit}
                    </p>
                  </div>
                </div>

                {/* Provenance & 4-Tier Timestamps */}
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-2 text-[11px] text-slate-500 pt-1 border-t border-slate-100">
                  <div>
                    <span className="font-semibold text-slate-700">Source Facility: </span>
                    <span>{event.source_lab_name}</span> ({event.source_system})
                    <p className="font-mono text-[10px] text-slate-400 truncate mt-0.5">
                      SHA256: {event.source_artifact_sha256}
                    </p>
                  </div>

                  <div className="space-y-0.5 font-mono text-[10px]">
                    <div className="flex justify-between">
                      <span className="text-slate-400">Effective (Draw):</span>
                      <span className="text-slate-700 font-medium">{event.effective_time}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-400">Recorded (Sign-off):</span>
                      <span className="text-slate-700">{event.recorded_time}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-400">Received (Ingested):</span>
                      <span className="text-slate-700">{event.received_time}</span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-slate-400">Available (Query):</span>
                      <span className="text-slate-700">{event.available_time}</span>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </Card>
    </div>
  );
};
