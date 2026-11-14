/**
 * DiaRisk AI: Types & Clinical Domain Model (V2-P49 / DiaRisk Extension).
 *
 * Models patient profiles, continuous glycemic trajectories, 6-indicator risk trees,
 * 5-tier medication adherence, future prediction bounds, organ complications,
 * TreeSHAP attribution, and 'What-If' digital twin simulation parameters.
 */

export type DatasetId = 'SYNTH_INDIA_T2D' | 'SHANGHAI_CGM' | 'UCI_130_INPATIENT';

export interface PatientSummaryItem {
  id: string;
  uhid: string;
  name: string;
  age: number;
  gender: 'Male' | 'Female' | 'Other';
  avatarUrl: string;
  datasetId: DatasetId;
  datasetName: string;
  diagnosis: string;
  lastHba1c: number;
  overallRiskPercent: number;
  riskCategory: 'High' | 'Moderate' | 'Low';
  badge: string;
}

export interface PatientProfile {
  id: string;
  uhid: string;
  name: string;
  age: number;
  gender: 'Male' | 'Female' | 'Other';
  avatarUrl: string;
  datasetId: DatasetId;
  datasetName: string;
  diagnosis: string;
  durationYears: number;
  bmi: number;
  bmiCategory: string;
  lastHba1c: number;
  lastHba1cDate: string;
  lastVisitDate: string;
  nextVisitDate: string;
  primaryDiabetologist: string;
  clinicName: string;
  phoneMasked: string;
}

export interface RiskOverview {
  overallRiskPercent: number;
  riskDeltaPercent: number;
  riskWindowDays: number;
  worseningControlProb: number;
  riskCategory: 'High' | 'Moderate' | 'Low';
  calloutText: string;
}

export interface KeyRiskIndicator {
  id: string;
  title: string;
  percentage: number;
  severity: 'High' | 'Moderate' | 'Low';
  deltaText: string;
  deltaDirection: 'up' | 'down';
  timeframe: string;
  iconName: 'trending-up' | 'pill' | 'activity' | 'alert-triangle' | 'heart' | 'droplet';
}

export interface DataQuality {
  scorePercent: number;
  label: 'Good' | 'Moderate' | 'Poor';
  recentGlucoseAvailable: boolean;
  medicationAvailable: boolean;
  missingValuesStatus: 'None' | 'Some missing' | 'High missingness';
  dataConsistencyStatus: 'Good' | 'Fair' | 'Under Review';
}

export interface GlucoseTrendPoint {
  date: string;
  dayLabel: string;
  fasting: number;
  postMeal: number;
}

export interface GlucoseVariability {
  meanGlucose: number;
  cvPercent: number;
  cvStatus: 'Normal (<33%)' | 'Elevated (33-36%)' | 'High (>36%)';
  tirPercent: number;
  inRangePercent: number; // 70-180 mg/dL
  highPercent: number;    // > 180 mg/dL
  lowPercent: number;     // < 70 mg/dL
}

export interface Hba1cTrendPoint {
  visitDate: string;
  quarterLabel: string;
  value: number;
  isTargetMet: boolean;
  isCurrentVisit: boolean;
}

export interface MedicationHistoryItem {
  id: string;
  name: string;
  dose: string;
  startDate: string;
  status: 'Ongoing' | 'Titrated' | 'Discontinued';
  adherencePercent: number;
  responseIndicator: 'Good response' | 'Partial response' | 'Limited response';
  evidenceTier: '1_PRESCRIPTION' | '2_DISPENSING' | '3_ADMINISTRATION' | '4_SELF_REPORT' | '5_VERIFIED_INGESTION';
}

export interface MedicationResponseTrendPoint {
  date: string;
  glucose: number;
  isBeforeChange: boolean;
}

export interface EarlyWarningAlert {
  id: string;
  title: string;
  severity: 'High' | 'Moderate' | 'Low';
  date: string;
  category: 'Glycemic' | 'Treatment' | 'Variability' | 'Adherence';
}

export interface FutureRiskTrajectoryPoint {
  daysAhead: number;
  label: string;
  predictedRisk: number;
  ciLower: number;
  ciUpper: number;
  simulatedRisk?: number;
}

export interface OrganComplication {
  id: string;
  organName: string;
  clinicalCondition: string;
  icon: 'kidney' | 'eye' | 'heart' | 'foot' | 'liver';
  currentRiskPercent: number;
  risk6Months: number;
  risk1Year: number;
  risk3Years: number;
  risk5Years: number;
  criticalThresholdYearsCurrent: number;
  criticalThresholdYearsOptimal: number;
  biomarkerTrajectory: string;
  clinicalActionNote: string;
}

export interface ShapDriver {
  id: string;
  featureName: string;
  category: 'Accelerator' | 'Decelerator';
  impactPercent: number;
  clinicalMeaning: string;
}

export interface ChronoMetrics {
  dawnPhenomenonDetected: boolean;
  dawnSurgeMgDl: number;
  somogyiEffectRisk: boolean;
  breakfastExcursionMgDl: number;
  lunchExcursionMgDl: number;
  dinnerExcursionMgDl: number;
  nocturnalHypoWindow: string;
}

export interface IndianDietMetrics {
  carbSensitivityCategory: 'High' | 'Moderate' | 'Balanced';
  stapleExcursionNotice: string;
  festivalSeasonWarningActive: boolean;
  festivalSpikeExpectedDelta: number;
  fiberProteinBufferingDeficit: boolean;
  practicalDietTip: string;
}

export interface CostOptimizationMetrics {
  currentMonthlyBrandedInr: number;
  genericJanAushadhiInr: number;
  monthlySavingsInr: number;
  savingsPercentage: number;
  estimatedHospitalizationPreventedInr: number;
}

export interface RecommendedActionItem {
  id: string;
  title: string;
  category: 'Medication' | 'Lifestyle' | 'Monitoring' | 'Follow-up';
  priority: 'High' | 'Medium' | 'Routine';
  description: string;
}

export interface OrganRiskScoreItem {
  name: string;
  percentageOrStage: string;
  level: 'Low' | 'Moderate' | 'High';
  gaugePercent: number;
  icon: 'heart' | 'kidney' | 'eye';
}

export interface OrganRiskScorecardData {
  overallSummary: string;
  scores: OrganRiskScoreItem[];
}

export interface CarePlanChecklistItem {
  id: string;
  testName: string;
  statusText: string;
  statusType: 'due_soon' | 'completed' | 'stable' | 'due_urgent' | 'controlled';
  icon: 'eye' | 'foot' | 'kidney' | 'lipid' | 'bp';
}

export interface Hba1cTwoYearTrendPoint {
  quarter: string;
  value: number;
}

export interface PatientBaselineIntake {
  vitals: {
    bloodPressure: string;
    systolicBp: number;
    diastolicBp: number;
    pulseBpm: number;
    weightKg: number;
    heightCm: number;
    waistCircumferenceCm: number;
  };
  labs: {
    fastingBloodSugarMgDl: number;
    postPrandialBloodSugarMgDl: number;
    baselineHba1c: number;
    serumCreatinineMgDl: number;
    egfrMlMin: number;
    kidneyStage: string;
    uacrMgG: number;
    totalCholesterolMgDl: number;
    ldlMgDl: number;
    hdlMgDl: number;
    triglyceridesMgDl: number;
  };
  datasetProvenance: {
    datasetSource: string;
    rawSubjectId: string;
    encounterCount: number;
    telemetryFrequency: string;
    missingValuesCount: number;
    sensorNoiseDetected: boolean;
    imputationMethod: string;
    checksumSha256: string;
  };
  modelFeatureVectorGlance: Array<{
    feature: string;
    value: string | number;
    description: string;
  }>;
}

export interface CompletePatientDatasetRecord {
  profile: PatientProfile;
  baselineIntake?: PatientBaselineIntake;
  riskOverview: RiskOverview;
  keyIndicators: KeyRiskIndicator[];
  dataQuality: DataQuality;
  glucoseTrend14Days: GlucoseTrendPoint[];
  glucoseVariability: GlucoseVariability;
  hba1cHistory: Hba1cTrendPoint[];
  hba1cTwoYearTrend?: Hba1cTwoYearTrendPoint[];
  medications: MedicationHistoryItem[];
  medicationResponseTrend: {
    changeDateLabel: string;
    points: MedicationResponseTrendPoint[];
  };
  earlyWarningAlerts: EarlyWarningAlert[];
  predictedRisk30Days: FutureRiskTrajectoryPoint[];
  organComplications: OrganComplication[];
  organRiskScorecard?: OrganRiskScorecardData;
  carePlanChecklist?: CarePlanChecklistItem[];
  shapDrivers: ShapDriver[];
  chronoMetrics: ChronoMetrics;
  dietMetrics: IndianDietMetrics;
  costMetrics: CostOptimizationMetrics;
  recommendedActions: RecommendedActionItem[];
}
