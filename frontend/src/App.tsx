import { useState, type FC } from 'react';
import { HeaderShell } from './components/ui/HeaderShell';
import { StatutoryDisclaimer } from './components/ui/StatutoryDisclaimer';
import { MetricCard } from './components/ui/Card';
import { Badge } from './components/ui/Badge';
import { Button } from './components/ui/Button';
import { APP_ROUTES } from './routes/routes';
import { Activity, Clock, Database } from 'lucide-react';

export const App: FC = () => {
  const [selectedRoute, setSelectedRoute] = useState<string>('PG-PAT-03');
  const [activeWindow, setActiveWindow] = useState<'6m' | '12m' | '24m' | 'all'>('24m');

  return (
    <div className="min-h-screen bg-surface-bg text-slate-900 flex flex-col font-clinical">
      {/* 1. Header Shell */}
      <HeaderShell
        clinicName="Apollo Sugar Clinic (Mumbai Central)"
        userName="Dr. Rajesh Sharma, MD"
        userRole="ROLE_CLINICIAN_RMP"
        onSearchClick={() => alert('Search palette opened (Cmd+K)')}
      />

      {/* 2. Main Patient / Clinical Workspace */}
      <main className="flex-1 max-w-7xl w-full mx-auto p-4 sm:p-6 flex flex-col gap-6">
        {/* Workspace Sub-header / Patient Profile Banner */}
        <section
          data-testid="patient-header-banner"
          className="bg-surface-card rounded-lg border border-surface-border p-4 shadow-sm flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4"
        >
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-lg font-bold text-slate-900">Ramesh V. Patel</h1>
              <Badge variant="neutral" size="sm">UHID: MUM-2024-8921</Badge>
              <Badge variant="info" size="sm">Active Outpatient</Badge>
            </div>
            <p className="text-xs text-slate-500 mt-1">
              58y Male • YOB: 1968 • Masked Mobile: +91 98*** **210 • BMI: 27.4 kg/m² • Primary Diabetologist: Dr. R. Sharma
            </p>
          </div>

          <div className="flex items-center gap-2 self-stretch sm:self-auto">
            <Button
              variant="outline"
              size="sm"
              data-testid="patient-vitals-intake-btn"
              onClick={() => alert('Vitals Intake Modal Opened')}
            >
              Intake Vitals
            </Button>
            <Button
              variant="primary"
              size="sm"
              data-testid="patient-active-encounter-btn"
              onClick={() => alert('Active Consultation Documentation Active')}
            >
              Document Visit
            </Button>
          </div>
        </section>

        {/* 4-Card Glanceable Summary Grid */}
        <section className="grid grid-cols-2 lg:grid-cols-4 gap-4" data-testid="glanceable-summary-header">
          <MetricCard
            title="Latest HbA1c"
            value="8.4"
            unit="%"
            status="critical"
            statusText="Uncontrolled"
            subtitle="14 Oct 2024 • Apollo Diagnostics"
            data-testid="metric-card-hba1c"
          />
          <MetricCard
            title="Renal (eGFR)"
            value="64"
            unit="mL/min/1.73m²"
            status="review"
            statusText="Stage G2"
            subtitle="Annual slope: -2.8 mL/min/yr"
            data-testid="metric-card-egfr"
          />
          <MetricCard
            title="Blood Pressure"
            value="138/84"
            unit="mmHg"
            status="review"
            statusText="Stage 1 HTN"
            subtitle="Sitting • Manual Sphygmomanometer"
            data-testid="metric-card-bp"
          />
          <MetricCard
            title="Med Adherence (PDC)"
            value="82"
            unit="%"
            status="stable"
            statusText="PDC >= 80%"
            subtitle="5-Tier Verified Ingestion Log"
            data-testid="metric-card-adherence"
          />
        </section>

        {/* Longitudinal Trajectory Canvas (SVG Visualization Area) */}
        <section
          data-testid="trajectory-workspace"
          className="bg-surface-card rounded-lg border border-surface-border shadow-sm p-4 flex flex-col gap-4"
        >
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-surface-border pb-3">
            <div>
              <h2 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                <Activity className="w-4 h-4 text-brand-primary" aria-hidden="true" />
                <span>Longitudinal Glycemic & Medication Trajectory</span>
              </h2>
              <p className="text-xs text-slate-500">
                Multi-year laboratory observations synchronized with 5-tier medication semantics.
              </p>
            </div>

            {/* Time Window Selectors */}
            <div className="flex items-center gap-1 bg-slate-100 p-0.5 rounded border border-slate-200">
              {(['6m', '12m', '24m', 'all'] as const).map((w) => (
                <button
                  key={w}
                  data-testid={`time-window-${w}-btn`}
                  onClick={() => setActiveWindow(w)}
                  className={`text-xs px-2.5 py-1 rounded font-medium transition-colors ${
                    activeWindow === w
                      ? 'bg-white text-slate-900 shadow-xs'
                      : 'text-slate-600 hover:text-slate-900'
                  }`}
                >
                  {w.toUpperCase()}
                </button>
              ))}
            </div>
          </div>

          {/* SVG Trajectory Canvas Mock */}
          <div
            data-testid="longitudinal-canvas"
            className="w-full h-48 bg-slate-50 border border-slate-200 rounded flex items-center justify-center relative overflow-hidden"
          >
            <div className="text-center p-4">
              <Clock className="w-6 h-6 text-slate-400 mx-auto mb-2" />
              <p className="text-xs font-medium text-slate-700">
                Longitudinal Canvas Active (Window: {activeWindow.toUpperCase()})
              </p>
              <p className="text-[11px] text-slate-500 mt-1">
                Displaying 18 discrete encounters across HbA1c, fasting plasma glucose, and 5-tier medication ledger.
              </p>
            </div>
          </div>

          {/* Medication Swimlanes */}
          <div className="border-t border-surface-border pt-3">
            <h3 className="text-xs font-bold text-slate-700 uppercase tracking-wide mb-2">
              Active Regimen & 5-Tier Semantic Ledger
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-2">
              <div className="p-2.5 bg-slate-50 border border-slate-200 rounded text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-slate-800">Metformin 1000mg ER</span>
                  <Badge variant="stable" size="sm">PDC: 91%</Badge>
                </div>
                <p className="text-[11px] text-slate-500 mt-0.5">Tier 5: Verified Ingestion • Oral BID</p>
              </div>

              <div className="p-2.5 bg-slate-50 border border-slate-200 rounded text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-slate-800">Dapagliflozin 10mg</span>
                  <Badge variant="stable" size="sm">PDC: 84%</Badge>
                </div>
                <p className="text-[11px] text-slate-500 mt-0.5">Tier 2: Pharmacy Dispensed • Oral OD</p>
              </div>

              <div className="p-2.5 bg-slate-50 border border-slate-200 rounded text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-slate-800">Glimepiride 2mg</span>
                  <Badge variant="review" size="sm">PDC: 71%</Badge>
                </div>
                <p className="text-[11px] text-slate-500 mt-0.5">Tier 4: Patient Self-Report • Refill Lag 14d</p>
              </div>
            </div>
          </div>
        </section>

        {/* Route Inventory Navigation & Architecture Explorer */}
        <section
          data-testid="route-inventory-explorer"
          className="bg-surface-card rounded-lg border border-surface-border shadow-sm p-4"
        >
          <div className="flex items-center justify-between mb-3">
            <div>
              <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                <Database className="w-4 h-4 text-brand-primary" aria-hidden="true" />
                <span>Frozen Application Sitemap & Route Matrix (V2-P07 / V2-P11)</span>
              </h3>
              <p className="text-xs text-slate-500">
                11 Authoritative client routes and 20 API endpoints with strict role-based access control.
              </p>
            </div>
          </div>

          <div className="overflow-x-auto border border-surface-border rounded">
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="bg-slate-50 text-slate-700 font-semibold border-b border-surface-border">
                  <th className="p-2.5">Route ID</th>
                  <th className="p-2.5">Title</th>
                  <th className="p-2.5">Path</th>
                  <th className="p-2.5">Section</th>
                  <th className="p-2.5">Required Role(s)</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-surface-border">
                {APP_ROUTES.map((route) => (
                  <tr
                    key={route.id}
                    onClick={() => setSelectedRoute(route.id)}
                    className={`cursor-pointer hover:bg-slate-50 transition-colors ${
                      selectedRoute === route.id ? 'bg-blue-50/60 font-medium' : ''
                    }`}
                  >
                    <td className="p-2.5 font-mono text-[11px] text-slate-600">{route.id}</td>
                    <td className="p-2.5 font-semibold text-slate-900">{route.title}</td>
                    <td className="p-2.5 font-mono text-slate-600 text-[11px]">{route.path}</td>
                    <td className="p-2.5">
                      <Badge variant="neutral" size="sm">{route.section}</Badge>
                    </td>
                    <td className="p-2.5 text-slate-600 text-[11px]">
                      {route.allowedRoles.join(', ')}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </main>

      {/* 3. Permanent Statutory Watermark Footer */}
      <StatutoryDisclaimer />
    </div>
  );
};
