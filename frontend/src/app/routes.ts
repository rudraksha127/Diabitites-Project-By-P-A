/**
 * MIND-DM Comprehensive Route Registry.
 * Defines the dual-level architecture:
 * 1. Research & Analysis Pipeline (/workflow)
 * 2. Individual Patient Review Workspace (/patients/:patientId/...)
 */

export interface RouteDefinition {
  path: string;
  title: string;
  category: 'Research' | 'Patient Workspace' | 'Enterprise' | 'Public';
  description: string;
}

export const MIND_DM_ROUTES: RouteDefinition[] = [
  // 1. Research & Project Level
  {
    path: '/workflow',
    title: 'Research Pipeline Journey',
    category: 'Research',
    description: 'Complete 8-stage longitudinal ML pipeline architecture and engineering specifications',
  },

  // 2. Patient Directory
  {
    path: '/patients',
    title: 'Patient Selection Directory',
    category: 'Patient Workspace',
    description: 'Searchable clinical cohort of 10 ground-truth diabetes phenotypes',
  },

  // 3. Patient Workspace (8 Sub-sections)
  {
    path: '/patients/:patientId/overview',
    title: '1. Patient Overview',
    category: 'Patient Workspace',
    description: 'Patient demographics, overall risk gauge, and baseline clinical intake',
  },
  {
    path: '/patients/:patientId/health-timeline',
    title: '2. Health Timeline',
    category: 'Patient Workspace',
    description: '14-day CGM glucose curves, 2-year HbA1c trajectory, and diurnal patterns',
  },
  {
    path: '/patients/:patientId/medication-response',
    title: '3. Medication & Response',
    category: 'Patient Workspace',
    description: '5-tier medication semantics, pre/post trajectory shifts, and PMBJP generic savings',
  },
  {
    path: '/patients/:patientId/risk-prediction',
    title: '4. Risk Prediction',
    category: 'Patient Workspace',
    description: 'Temperature-scaled GBDT inference, 30-day forecast, and TreeSHAP attributions',
  },
  {
    path: '/patients/:patientId/early-warnings',
    title: '5. Early Warnings',
    category: 'Patient Workspace',
    description: 'Escalation indicators, glycemic instability alerts, and non-adherence detection',
  },
  {
    path: '/patients/:patientId/data-quality',
    title: '6. Data Quality',
    category: 'Patient Workspace',
    description: 'Sensor completeness score, missingness masks, and Indian phenotype alignment',
  },
  {
    path: '/patients/:patientId/complication-risk',
    title: '7. Complication Risk',
    category: 'Patient Workspace',
    description: '3-Organ speedometers (Cardiovascular, eGFR Renal, Retinopathy stages)',
  },
  {
    path: '/patients/:patientId/care-plan',
    title: '8. Care Plan',
    category: 'Patient Workspace',
    description: 'Actionable clinical guidelines, exam checklists, and bilingual patient handouts',
  },

  // Enterprise & Public
  {
    path: '/dashboard',
    title: 'DiaRisk AI Unified Dashboard',
    category: 'Enterprise',
    description: 'Unified high-density clinical dashboard view',
  },
  {
    path: '/login',
    title: 'Clinician Login',
    category: 'Public',
    description: 'Identity authentication & RBAC boundary',
  },
];
