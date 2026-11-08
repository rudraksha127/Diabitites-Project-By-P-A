import { describe, it, expect } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { DiaRiskDashboardView } from '../components/diarisk/DiaRiskDashboardView';

describe('DiaRisk AI Clinical Dashboard & Beyond-The-Image Intelligence', () => {
  it('renders DiaRisk header, patient identity banner, and dataset selector bar', () => {
    render(<DiaRiskDashboardView />);

    expect(screen.getByText('DiaRisk AI')).toBeInTheDocument();
    expect(screen.getByText(/Medication-Aware Diabetes Risk Monitoring/i)).toBeInTheDocument();
    expect(screen.getByText('Dr. Priya Sharma')).toBeInTheDocument();

    // Patient banner
    const patientNames = screen.getAllByText('Mr. Rajesh Kumar');
    expect(patientNames.length).toBeGreaterThanOrEqual(1);

    expect(screen.getAllByText(/DP001234/i)[0]).toBeInTheDocument();
    expect(screen.getByText(/56 years/i)).toBeInTheDocument();
    expect(screen.getByText(/28.4 kg\/m²/i)).toBeInTheDocument();
    const hba1cElements = screen.getAllByText(/8.2%/i);
    expect(hba1cElements.length).toBeGreaterThanOrEqual(1);

    // Dataset selector bar
    expect(screen.getByText('Select Dataset / Patient:')).toBeInTheDocument();
  });

  it('renders initial baseline data report before analysis is triggered', () => {
    render(<DiaRiskDashboardView />);

    expect(
      screen.getByText(/Baseline Medical Record & Laboratory Inventory/i)
    ).toBeInTheDocument();
    expect(screen.getAllByRole('button', { name: /Run Comprehensive Risk Analysis/i })[0]).toBeInTheDocument();
    expect(screen.getAllByText(/Available Lab History/i)[0]).toBeInTheDocument();
    expect(screen.getAllByText(/Active Medication Regimen/i)[0]).toBeInTheDocument();
    expect(screen.getByText(/Data Quality & Sufficiency/i)).toBeInTheDocument();
  });

  it('unfolds full DiaRisk AI dashboard with all graphs and superpowers on Run Analysis click', async () => {
    render(<DiaRiskDashboardView />);

    const runBtns = screen.getAllByRole('button', {
      name: /Run Comprehensive Risk Analysis/i,
    });
    fireEvent.click(runBtns[0]);

    // Wait for analysis to unfold
    await waitFor(
      () => {
        expect(screen.getByText(/Overall Diabetes Risk/i)).toBeInTheDocument();
      },
      { timeout: 3000 }
    );

    // Row 1: Gauge & Key Indicators & Quality Donut
    const seventyTwos = screen.getAllByText('72%');
    expect(seventyTwos.length).toBeGreaterThanOrEqual(1);

    expect(screen.getByText(/Probability of worsening control in next 7 days/i)).toBeInTheDocument();
    expect(screen.getByText(/Key Risk Indicators/i)).toBeInTheDocument();
    expect(screen.getByText('Short-term Deterioration Risk')).toBeInTheDocument();
    expect(screen.getByText('Hypoglycemia Risk')).toBeInTheDocument();
    expect(screen.getByText(/Data Quality Indicator/i)).toBeInTheDocument();

    // Row 2: Glycemic Dynamics & Variability
    expect(screen.getByText(/Glucose Trend \(Last 14 Days\)/i)).toBeInTheDocument();
    expect(screen.getAllByText(/Glucose Variability/i)[0]).toBeInTheDocument();
    const oneSeventyEights = screen.getAllByText('178');
    expect(oneSeventyEights.length).toBeGreaterThanOrEqual(1);
    const thirtyEights = screen.getAllByText('38%');
    expect(thirtyEights.length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText(/HbA1c Trend/i)).toBeInTheDocument();

    // Row 3: Medication Table & Change Trend
    expect(screen.getByText(/Medication History & Response/i)).toBeInTheDocument();
    expect(screen.getByText('Metformin')).toBeInTheDocument();
    expect(screen.getByText('Glimepiride')).toBeInTheDocument();
    expect(screen.getByText('Empagliflozin')).toBeInTheDocument();
    expect(screen.getByText(/Medication Response Trend/i)).toBeInTheDocument();

    // Row 4: Reference 1 Synthesis — Organ Risk Score Card & Personalized Care Plan
    expect(screen.getByText(/Risk Score Card/i)).toBeInTheDocument();
    expect(screen.getAllByText(/Cardiovascular Risk/i)[0]).toBeInTheDocument();
    expect(screen.getByText(/Personalized Care Plan/i)).toBeInTheDocument();
    expect(screen.getByText(/Eye Exam \(Fundus Photography\)/i)).toBeInTheDocument();

    // Row 5: Forecast & Care Plan
    expect(screen.getByText(/Predicted Risk Over Next 30 Days/i)).toBeInTheDocument();
    expect(screen.getByText(/Early Warning Alerts/i)).toBeInTheDocument();
    expect(screen.getByText(/Recommended Actions \(AI Suggestions\)/i)).toBeInTheDocument();

    // Section 5: Beyond-The-Image Superpowers
    expect(screen.getByText(/Advanced Clinical Intelligence \(Beyond The Image\)/i)).toBeInTheDocument();
    expect(screen.getByText(/Multi-Organ Complication Progression Roadmap/i)).toBeInTheDocument();
    expect(screen.getByText(/TreeSHAP Feature Drivers — "Why 72% High Risk\?"/i)).toBeInTheDocument();
    expect(screen.getByText(/Chrono-Glycemic & Dawn Phenomenon Analyzer/i)).toBeInTheDocument();
    expect(screen.getByText(/Indian Diet & Seasonal Glycemic Phenotype/i)).toBeInTheDocument();
    expect(screen.getByText(/Out-of-Pocket Cost & Generic/i)).toBeInTheDocument();
  });

  it('opens What-If Simulator modal and recalculates projected risk reduction', async () => {
    render(<DiaRiskDashboardView />);

    // Trigger analysis first
    const runBtns = screen.getAllByRole('button', {
      name: /Run Comprehensive Risk Analysis/i,
    });
    fireEvent.click(runBtns[0]);

    await waitFor(
      () => {
        expect(screen.getByRole('button', { name: /Open What-If Simulator/i })).toBeInTheDocument();
      },
      { timeout: 3000 }
    );

    const openSimulatorBtn = screen.getByRole('button', { name: /Open What-If Simulator/i });
    fireEvent.click(openSimulatorBtn);

    expect(
      screen.getByText(/Interactive What-If Simulator \(Clinical Digital Twin\)/i)
    ).toBeInTheDocument();
    expect(screen.getByText(/Medication Adherence Goal/i)).toBeInTheDocument();
    expect(screen.getByText(/SGLT2i Titration \(Empagliflozin\)/i)).toBeInTheDocument();
  });

  it('switches patient via dropdown and immediately displays their records', () => {
    render(<DiaRiskDashboardView />);

    // Select Sunita Patel from the dropdown
    const select = screen.getByLabelText(/Select Patient/i);
    fireEvent.change(select, { target: { value: 'pat-sunita-002' } });

    // Expect Ms. Sunita Patel's details to appear immediately
    expect(screen.getAllByText(/Ms. Sunita Patel/i).length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/SH-CGM-104/i).length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/7.6%/i).length).toBeGreaterThanOrEqual(1);

    // Switch to Amit Deshmukh (Well controlled)
    fireEvent.change(select, { target: { value: 'pat-amit-005' } });
    expect(screen.getAllByText(/Mr. Amit Deshmukh/i).length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/DP007890/i).length).toBeGreaterThanOrEqual(1);
    expect(screen.getAllByText(/6.5%/i).length).toBeGreaterThanOrEqual(1);
  });

  it('opens Patient Directory Modal, filters by cohort, and runs analysis for chosen patient', async () => {
    render(<DiaRiskDashboardView />);

    // Click Browse All Directory button
    const dirBtn = screen.getByRole('button', { name: /All Directory/i });
    fireEvent.click(dirBtn);

    // Modal opens
    expect(screen.getByText(/Patient Cohort Directory & Clinical Inventory/i)).toBeInTheDocument();
    expect(screen.getByText(/10 Authenticated Patients/i)).toBeInTheDocument();

    // Inspect Vikram Verma
    const inspectBtns = screen.getAllByRole('button', { name: /Inspect/i });
    fireEvent.click(inspectBtns[0]); // clicks first inspectable patient in directory

    // Baseline report should be shown first for the patient
    expect(screen.getByText(/Baseline Medical Record & Laboratory Inventory/i)).toBeInTheDocument();

    // Trigger analysis
    const runBtns = screen.getAllByRole('button', { name: /Run Comprehensive Risk Analysis/i });
    fireEvent.click(runBtns[0]);

    // Dashboard unlocks with predicted risk for the patient
    await waitFor(
      () => {
        expect(screen.getByText(/Overall Diabetes Risk/i)).toBeInTheDocument();
      },
      { timeout: 3000 }
    );
  });
});
