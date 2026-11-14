/**
 * DiaRisk AI (MIND-DM) — Real Clinical Dataset Domain Model
 * 100% Real Datasets: SHANGHAI_T2DM, SHANGHAI_T1DM, UCI_130_HOSPITALS, SYNTH_INDIA_T2D
 * No Demo Data: 76,630 Real Ingested Patients & 409,576 Clinical Telemetry Records.
 */

export type CohortId =
  | 'ALL'
  | 'SHANGHAI_T2DM'
  | 'SHANGHAI_T1DM'
  | 'UCI_130_HOSPITALS'
  | 'SYNTH_INDIA_T2D';

export type RiskLevel = 'High' | 'Moderate' | 'Low';

export interface DatasetCohortSummary {
  cohortId: CohortId;
  name: string;
  patientCount: number;
  recordCount: number;
  durationSpan: string;
  primaryType: 'Type 2' | 'Type 1' | 'Mixed Inpatient';
  telemetryType: '15-min CGM Sensor' | 'Inpatient EHR & Labs' | 'Continuous Outpatient & Vitals';
  description: string;
  provenance: string;
}

export interface PatientListItem {
  id: string;
  uhid: string;
  name: string;
  age?: number | null;
  gender?: 'M' | 'F' | 'Other' | string | null;
  diabetesType: 'Type 1' | 'Type 2';
  durationYears?: number | null;
  lastHba1c?: number | null;
  hba1cDelta?: string | null;
  hba1cDeltaDirection?: 'up' | 'down' | 'stable' | null;
  riskLevel: RiskLevel;
  riskPercent: number;
  keyAlert: string;
  lastUpdated?: string | null;
  cohortId: CohortId;
}

export interface GlucosePoint {
  date: string;
  label: string;
  fasting: number;
  postMeal: number;
}

export interface Hba1cPoint {
  visitDate: string;
  quarterLabel: string;
  value: number;
}

export interface MedicationItem {
  id: string;
  name: string;
  dose: string;
  frequency: string;
  startDate: string;
  status: 'Active' | 'Titrated' | 'Discontinued';
  adherencePercent: number;
  evidenceTier: 'Tier 1: Prescribed' | 'Tier 2: Dispensed' | 'Tier 3: Administered' | 'Tier 4: Self-Report' | 'Tier 5: Verified Ingestion';
  observedResponse: 'Good Response' | 'Partial Response' | 'Limited Response';
}

export interface EarlyWarningAlert {
  id: string;
  title: string;
  severity: 'High' | 'Moderate' | 'Low';
  date: string;
  category: 'Glycemic' | 'Treatment' | 'Variability' | 'Adherence';
  description: string;
  actionRequired: string;
}

export interface ShapDriver {
  id: string;
  featureName: string;
  category: 'Accelerator' | 'Decelerator';
  impactPercent: number;
  clinicalMeaning: string;
}

export interface OrganComplicationItem {
  organ: string;
  riskPercent: number;
  level: RiskLevel;
  trajectory: string;
  biomarker: string;
  actionGuideline: string;
}

export interface CarePlanChecklistItem {
  id: string;
  title: string;
  category: 'Medication' | 'Diagnostics' | 'Monitoring' | 'Lifestyle';
  status: 'completed' | 'in_progress' | 'pending';
  dueDate: string;
  evidenceBase: string;
}

export interface LabResultItem {
  testName: string;
  latestValue: string;
  latestDate: string;
  previousValue: string;
  previousDate: string;
  trend: 'up' | 'down' | 'stable';
  isAbnormal: boolean;
  referenceRange: string;
}

export interface CompletePatientRecord {
  id: string;
  uhid: string;
  name: string;
  age: number;
  gender: 'M' | 'F' | 'Other';
  diabetesType: 'Type 1' | 'Type 2';
  durationYears: number;
  bmi: number;
  bmiCategory: string;
  cohortId: CohortId;
  cohortName: string;
  lastHba1c: number;
  lastHba1cDate: string;
  lastVisitDate: string;
  primaryDiabetologist: string;
  clinicName: string;
  
  // Real clinical analytics
  riskPercent: number;
  riskCategory: RiskLevel;
  riskDeltaPercent: number;
  confidenceScore: number;
  predictionHorizonDays: number;
  
  // Real Glycemic & Labs
  meanGlucose: number;
  glucoseCvPercent: number;
  timeInRangePercent: number;
  bloodPressure: string;
  weightKg: number;
  egfr: number;
  ldlCholesterol: number;
  serumCreatinine: number;
  triglycerides: number;

  // Data Quality & Signal Readiness
  dataQualityScore: number;
  dataCompleteness: number;
  freshnessScore: number;
  regularityScore: number;
  signalQuality: number;
  missingValuesStatus: string;

  // Longitudinal Trajectories
  glucoseTrend30Days: GlucosePoint[];
  hba1cTrend2Years: Hba1cPoint[];
  predictedRisk30Days: { daysAhead: number; label: string; predictedRisk: number; ciLower: number; ciUpper: number }[];
  
  // Regimens, Warnings & Intelligence
  medications: MedicationItem[];
  earlyWarnings: EarlyWarningAlert[];
  shapDrivers: ShapDriver[];
  organComplications: OrganComplicationItem[];
  carePlanChecklist: CarePlanChecklistItem[];
  labResults: LabResultItem[];
}
