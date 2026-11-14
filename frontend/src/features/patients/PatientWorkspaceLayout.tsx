import { type FC, useState } from 'react';
import {
  Activity,
  Calendar,
  ChevronDown,
  Clock,
  FileText,
  Heart,
  LineChart,
  Pill,
  ShieldAlert,
  Sparkles,
  Users,
  Search,
  ExternalLink,
  ChevronRight,
  ShieldCheck,
  AlertTriangle,
} from 'lucide-react';
import { MOCK_PATIENT_RECORDS, getPatientRecordById, RAJESH_KUMAR_RECORD, type PatientRecord } from '../overview/mockData';
import { BaselineReportView } from '../overview/BaselineReportView';
import { KeyRiskCardsGrid } from '../overview/KeyRiskCardsGrid';
import { OverallRiskGauge } from '../risk-prediction/OverallRiskGauge';
import { DataQualityDonut } from '../data-quality/DataQualityDonut';
import { GlucoseTrendChart } from '../../components/charts/GlucoseTrendChart';
import { GlucoseVariabilityCard } from '../health-timeline/GlucoseVariabilityCard';
import { HbA1cTrendChart } from '../../components/charts/HbA1cTrendChart';
import { Hba1cTwoYearTrendChart } from '../../components/charts/Hba1cTwoYearTrendChart';
import { MedicationHistoryTable } from '../medication-response/MedicationHistoryTable';
import { MedicationResponseTrend } from '../medication-response/MedicationResponseTrend';
import { EarlyWarningAlertsList } from '../early-warnings/EarlyWarningAlertsList';
import { PredictedRiskTrajectory } from '../risk-prediction/PredictedRiskTrajectory';
import { RecommendedActionsCarePlan } from '../care-plan/RecommendedActionsCarePlan';
import { OrganRiskScoreCard } from '../complication-risk/OrganRiskScoreCard';
import { MultiOrganComplicationsCard } from '../complication-risk/MultiOrganComplicationsCard';
import { PersonalizedCarePlanTable } from '../care-plan/PersonalizedCarePlanTable';
import { TreeShapDriversCard } from '../risk-prediction/TreeShapDriversCard';
import { WhatIfSimulatorModal } from '../risk-prediction/WhatIfSimulatorModal';
import { ConsultationSoapAndHandoutModal } from '../care-plan/ConsultationSoapAndHandoutModal';
import { CostOptimizationCard } from '../medication-response/CostOptimizationCard';
import { IndianDietPhenotypeCard } from '../data-quality/IndianDietPhenotypeCard';
import { ChronoGlycemicCard } from '../health-timeline/ChronoGlycemicCard';
import { PatientDirectoryModal } from './PatientDirectoryModal';

export type PatientSection =
  | 'overview'
  | 'health-timeline'
  | 'medication-response'
  | 'risk-prediction'
  | 'early-warnings'
  | 'data-quality'
  | 'complication-risk'
  | 'care-plan';

interface PatientWorkspaceLayoutProps {
  currentPatientId?: string;
  initialSection?: PatientSection;
  onNavigateToWorkflow?: () => void;
  onNavigateToPatients?: () => void;
  onSelectPatient?: (patientId: string) => void;
}

export const PatientWorkspaceLayout: FC<PatientWorkspaceLayoutProps> = ({
  currentPatientId = 'DP001234',
  initialSection = 'overview',
  onNavigateToWorkflow,
  onNavigateToPatients,
  onSelectPatient,
}) => {
  const [selectedPatientId, setSelectedPatientId] = useState<string>(currentPatientId);
  const [activeSection, setActiveSection] = useState<PatientSection>(initialSection);
  const [isPatientModalOpen, setIsPatientModalOpen] = useState(false);
  const [isSoapModalOpen, setIsSoapModalOpen] = useState(false);
  const [isSimulatorOpen, setIsSimulatorOpen] = useState(false);
  const [hasRunAnalysis, setHasRunAnalysis] = useState(true);

  const patient: PatientRecord = getPatientRecordById(selectedPatientId);

  const handlePatientChange = (id: string) => {
    setSelectedPatientId(id);
    if (onSelectPatient) {
      onSelectPatient(id);
    }
  };

  const SECTIONS: { id: PatientSection; title: string; icon: typeof Activity; badge?: string }[] = [
    { id: 'overview', title: '1. Overview', icon: Activity },
    { id: 'health-timeline', title: '2. Health Timeline', icon: LineChart },
    { id: 'medication-response', title: '3. Medication & Response', icon: Pill },
    { id: 'risk-prediction', title: '4. Risk Prediction', icon: Sparkles },
    { id: 'early-warnings', title: '5. Early Warnings', icon: AlertTriangle, badge: String(patient.earlyWarnings.length) },
    { id: 'data-quality', title: '6. Data Quality', icon: ShieldCheck, badge: `${patient.dataQuality.completenessPercentage}%` },
    { id: 'complication-risk', title: '7. Complication Risk', icon: Heart },
    { id: 'care-plan', title: '8. Care Plan', icon: FileText },
  ];

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col font-clinical">
      {/* Top Application Context Bar */}
      <header className="bg-slate-900 text-white px-6 py-3 sticky top-0 z-40 border-b border-slate-800 shadow-sm">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="flex items-center gap-2">
              <span className="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse" />
              <span className="font-extrabold text-sm tracking-tight text-white">MIND-DM</span>
            </div>
            <span className="text-slate-500 hidden md:inline">|</span>
            <span className="text-xs text-slate-300 font-medium hidden md:inline">
              Patient Clinical Review Workspace
            </span>
          </div>

          <div className="flex items-center gap-2 flex-wrap">
            {onNavigateToWorkflow && (
              <button
                onClick={onNavigateToWorkflow}
                className="px-3 py-1.5 text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-lg transition-colors flex items-center gap-1.5 border border-slate-700"
              >
                <Activity className="w-3.5 h-3.5 text-blue-400" />
                Research Pipeline
              </button>
            )}
            {onNavigateToPatients && (
              <button
                onClick={onNavigateToPatients}
                className="px-3 py-1.5 text-xs font-semibold bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-lg transition-colors flex items-center gap-1.5 border border-slate-700"
              >
                <Users className="w-3.5 h-3.5 text-emerald-400" />
                All Patients (10)
              </button>
            )}
            <button
              onClick={() => setIsPatientModalOpen(true)}
              className="px-3 py-1.5 text-xs font-bold bg-blue-600 hover:bg-blue-500 text-white rounded-lg transition-colors flex items-center gap-1.5 shadow-xs"
            >
              <Search className="w-3.5 h-3.5" />
              Switch Patient ({patient.demographics.fullName.split(' ')[1] || 'Patient'})
            </button>
          </div>
        </div>
      </header>

      {/* Patient Identity Banner */}
      <section className="bg-white border-b border-slate-200 px-6 py-4 shadow-xs">
        <div className="max-w-7xl mx-auto flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-xl bg-gradient-to-tr from-blue-700 to-indigo-600 flex items-center justify-center text-white font-bold text-lg shadow-sm">
              {patient.demographics.fullName.charAt(0)}
            </div>
            <div>
              <div className="flex items-center gap-2.5 flex-wrap">
                <h1 className="text-xl font-bold text-slate-900 tracking-tight">
                  {patient.demographics.fullName}
                </h1>
                <span className="px-2 py-0.5 text-xs font-mono font-bold bg-slate-100 text-slate-700 rounded border border-slate-200">
                  ID: {patient.demographics.id}
                </span>
                <span
                  className={`px-2 py-0.5 text-xs font-bold rounded ${patient.overallRisk.level === 'High Risk'
                      ? 'bg-red-100 text-red-800'
                      : patient.overallRisk.level === 'Moderate'
                        ? 'bg-amber-100 text-amber-800'
                        : 'bg-emerald-100 text-emerald-800'
                    }`}
                >
                  {patient.overallRisk.level} ({patient.overallRisk.score}%)
                </span>
              </div>
              <div className="flex items-center gap-4 text-xs text-slate-500 mt-1 flex-wrap font-medium">
                <span>{patient.demographics.diagnosis}</span>
                <span>•</span>
                <span>Age {patient.demographics.age}y ({patient.demographics.gender})</span>
                <span>•</span>
                <span>BMI {patient.demographics.bmi} kg/m²</span>
                <span>•</span>
                <span className="font-semibold text-slate-800">
                  Last HbA1c: {patient.demographics.lastHba1c}% ({patient.demographics.lastHba1cDate})
                </span>
              </div>
            </div>
          </div>

          <div className="flex items-center gap-2 flex-wrap">
            <button
              onClick={() => setIsSoapModalOpen(true)}
              className="px-3 py-2 bg-slate-100 hover:bg-slate-200 text-slate-800 text-xs font-bold rounded-lg border border-slate-300 transition-colors flex items-center gap-1.5"
            >
              <FileText className="w-3.5 h-3.5 text-slate-600" />
              SOAP Note & Handout
            </button>
            <button
              onClick={() => setIsSimulatorOpen(true)}
              className="px-3 py-2 bg-indigo-50 hover:bg-indigo-100 text-indigo-700 text-xs font-bold rounded-lg border border-indigo-200 transition-colors flex items-center gap-1.5"
            >
              <Sparkles className="w-3.5 h-3.5 text-indigo-600" />
              What-If Simulator
            </button>
          </div>
        </div>
      </section>

      {/* 8-Section Navigation Ribbon */}
      <nav className="bg-slate-100 border-b border-slate-200 px-6 sticky top-[57px] z-30 overflow-x-auto">
        <div className="max-w-7xl mx-auto flex items-center gap-1 py-1.5">
          {SECTIONS.map((sec) => {
            const Icon = sec.icon;
            const isActive = activeSection === sec.id;
            return (
              <button
                key={sec.id}
                onClick={() => setActiveSection(sec.id)}
                className={`px-3 py-2 text-xs font-bold rounded-lg transition-all flex items-center gap-1.5 whitespace-nowrap ${isActive
                    ? 'bg-blue-600 text-white shadow-xs'
                    : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/70'
                  }`}
              >
                <Icon className={`w-3.5 h-3.5 ${isActive ? 'text-white' : 'text-slate-500'}`} />
                <span>{sec.title}</span>
                {sec.badge && (
                  <span
                    className={`ml-1 text-[10px] font-mono px-1.5 py-0.2 rounded-full ${isActive ? 'bg-white/20 text-white' : 'bg-slate-200 text-slate-700'
                      }`}
                  >
                    {sec.badge}
                  </span>
                )}
              </button>
            );
          })}
        </div>
      </nav>

      {/* Dynamic Section Content Region */}
      <main className="max-w-7xl mx-auto px-6 py-6 flex-1 w-full space-y-6">
        {/* Section 1: Overview */}
        {activeSection === 'overview' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-1">
                <OverallRiskGauge
                  score={patient.overallRisk.score}
                  level={patient.overallRisk.level}
                  changeStatement={patient.overallRisk.changeStatement}
                />
              </div>
              <div className="lg:col-span-2">
                <KeyRiskCardsGrid indicators={patient.keyRiskIndicators} />
              </div>
            </div>

            {/* Baseline Record Inspection */}
            <div className="bg-white rounded-xl border border-slate-200 p-6 space-y-4 shadow-xs">
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="text-base font-bold text-slate-900">
                    Patient Medical Intake & 36-Feature Vector Baseline
                  </h3>
                  <p className="text-xs text-slate-500">
                    Pre-analysis longitudinal observations and verified clinical input vectors for {patient.demographics.fullName}.
                  </p>
                </div>
              </div>
              <BaselineReportView
                record={RAJESH_KUMAR_RECORD}
                onRunAnalysis={() => setHasRunAnalysis(true)}
                isAnalyzing={false}
              />
            </div>
          </div>
        )}

        {/* Section 2: Health Timeline */}
        {activeSection === 'health-timeline' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2 space-y-6">
                <GlucoseTrendChart
                  data={patient.glucoseTrend14Days}
                  targetMin={patient.glucoseVariability.targetMin}
                  targetMax={patient.glucoseVariability.targetMax}
                />
                <Hba1cTwoYearTrendChart data={patient.hba1cTwoYearTrend} />
              </div>
              <div className="space-y-6">
                <GlucoseVariabilityCard variability={patient.glucoseVariability} />
                <HbA1cTrendChart data={patient.hba1cQuarterlyTrend} target={7.0} />
                <ChronoGlycemicCard patient={patient} />
              </div>
            </div>
          </div>
        )}

        {/* Section 3: Medication & Response */}
        {activeSection === 'medication-response' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-2">
                <MedicationHistoryTable medications={patient.medications} />
              </div>
              <div>
                <CostOptimizationCard patient={patient} />
              </div>
            </div>
            <MedicationResponseTrend
              data={patient.medicationResponseTrend.dataPoints}
              changeDateLabel={patient.medicationResponseTrend.changeDateLabel}
            />
          </div>
        )}

        {/* Section 4: Risk Prediction */}
        {activeSection === 'risk-prediction' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
              <div className="lg:col-span-1">
                <OverallRiskGauge
                  score={patient.overallRisk.score}
                  level={patient.overallRisk.level}
                  changeStatement={patient.overallRisk.changeStatement}
                />
              </div>
              <div className="lg:col-span-2">
                <PredictedRiskTrajectory trajectory={patient.predictedRiskTrajectory} />
              </div>
            </div>
            <TreeShapDriversCard patient={patient} />
          </div>
        )}

        {/* Section 5: Early Warnings */}
        {activeSection === 'early-warnings' && (
          <div className="space-y-6">
            <EarlyWarningAlertsList alerts={patient.earlyWarnings} />
          </div>
        )}

        {/* Section 6: Data Quality */}
        {activeSection === 'data-quality' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <DataQualityDonut quality={patient.dataQuality} />
              <IndianDietPhenotypeCard patient={patient} />
            </div>
          </div>
        )}

        {/* Section 7: Complication Risk */}
        {activeSection === 'complication-risk' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <OrganRiskScoreCard organRisks={patient.organRisks} />
              <MultiOrganComplicationsCard patient={patient} />
            </div>
          </div>
        )}

        {/* Section 8: Care Plan */}
        {activeSection === 'care-plan' && (
          <div className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <RecommendedActionsCarePlan actions={patient.carePlan.actions} />
              <PersonalizedCarePlanTable items={patient.carePlan.checklist} />
            </div>
          </div>
        )}
      </main>

      {/* Modals */}
      <PatientDirectoryModal
        isOpen={isPatientModalOpen}
        onClose={() => setIsPatientModalOpen(false)}
        selectedPatientId={selectedPatientId}
        onSelectPatient={handlePatientChange}
      />

      <ConsultationSoapAndHandoutModal
        isOpen={isSoapModalOpen}
        onClose={() => setIsSoapModalOpen(false)}
        patient={patient}
      />

      <WhatIfSimulatorModal
        isOpen={isSimulatorOpen}
        onClose={() => setIsSimulatorOpen(false)}
        patient={patient}
      />

      {/* Statutory Footer */}
      <footer className="bg-white border-t border-slate-200 py-3 px-6 text-center text-xs text-slate-500">
        Non-Device Clinical Decision Support (US FDA 520(o) / CDSCO MDR 2017). Registered Medical Practitioner retains final clinical judgment.
      </footer>
    </div>
  );
};
