import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import { App } from '../App';
import { Button } from '../components/ui/Button';
import { ErrorDisplay } from '../components/ui/ErrorDisplay';
import { ProblemDetails } from '../api/types';

describe('V2-P36 Application Foundation & Design System', () => {
  it('renders application shell with header, clinic identifier, and search button', () => {
    render(<App />);

    expect(screen.getByRole('banner')).toBeInTheDocument();
    expect(screen.getByText('MIND-DM')).toBeInTheDocument();
    expect(screen.getByText(/Apollo Sugar Clinic/i)).toBeInTheDocument();
    expect(screen.getByTestId('nav-search-btn')).toBeInTheDocument();
  });

  it('renders permanent non-device CDS statutory watermark footer conforming to FDA 520(o)', () => {
    render(<App />);

    const watermark = screen.getByTestId('statutory-disclaimer-watermark');
    expect(watermark).toBeInTheDocument();
    expect(watermark).toHaveTextContent(/Non-Device Clinical Decision Support/i);
    expect(watermark).toHaveTextContent(/Treat the Patient, Not the Prediction/i);
    expect(watermark).toHaveTextContent(/Not an autonomous diagnostic device/i);
    expect(watermark).toHaveTextContent(/Cloudflare/i);
    expect(watermark).toHaveTextContent(/Zoho Cloud/i);
  });

  it('renders 4-card glanceable summary grid with tabular-nums typography', () => {
    render(<App />);

    const summaryGrid = screen.getByTestId('glanceable-summary-header');
    expect(summaryGrid).toBeInTheDocument();

    expect(screen.getByTestId('metric-card-hba1c')).toBeInTheDocument();
    expect(screen.getByText('8.4')).toHaveClass('tabular-nums');

    expect(screen.getByTestId('metric-card-egfr')).toBeInTheDocument();
    expect(screen.getByText('64')).toHaveClass('tabular-nums');

    expect(screen.getByTestId('metric-card-bp')).toBeInTheDocument();
    expect(screen.getByText('138/84')).toHaveClass('tabular-nums');

    expect(screen.getByTestId('metric-card-adherence')).toBeInTheDocument();
    expect(screen.getByText('82')).toHaveClass('tabular-nums');
  });

  it('renders longitudinal trajectory workspace with time window controls', () => {
    render(<App />);

    expect(screen.getByTestId('trajectory-workspace')).toBeInTheDocument();
    expect(screen.getByTestId('time-window-6m-btn')).toBeInTheDocument();
    expect(screen.getByTestId('time-window-12m-btn')).toBeInTheDocument();
    expect(screen.getByTestId('time-window-24m-btn')).toBeInTheDocument();
    expect(screen.getByTestId('time-window-all-btn')).toBeInTheDocument();
  });

  it('renders 5-tier medication semantics ledger in the patient workspace', () => {
    render(<App />);

    expect(screen.getByText(/Metformin 1000mg ER/i)).toBeInTheDocument();
    expect(screen.getByText(/Tier 5: Verified Ingestion/i)).toBeInTheDocument();
    expect(screen.getByText(/Tier 2: Pharmacy Dispensed/i)).toBeInTheDocument();
    expect(screen.getByText(/Tier 4: Patient Self-Report/i)).toBeInTheDocument();
  });

  it('renders authoritative route inventory table conforming to V2-P07', () => {
    render(<App />);

    expect(screen.getByTestId('route-inventory-explorer')).toBeInTheDocument();
    expect(screen.getByText('PG-PAT-03')).toBeInTheDocument();
    expect(screen.getByText('PG-ING-01')).toBeInTheDocument();
    expect(screen.getByText('PG-DPDP-01')).toBeInTheDocument();
  });

  it('Button component renders variants, handles loading state, and respects disabled attribute', () => {
    const handleClick = vi.fn();
    const { rerender } = render(
      <Button variant="primary" onClick={handleClick} data-testid="test-btn">
        Click Me
      </Button>
    );

    const btn = screen.getByTestId('test-btn');
    expect(btn).toHaveClass('bg-brand-primary');

    rerender(
      <Button variant="primary" isLoading={true} data-testid="test-btn">
        Saving...
      </Button>
    );
    expect(btn).toBeDisabled();
  });

  it('ErrorDisplay component visualizes RFC 7807 problem details with error code and trace ID', () => {
    const sampleProblem: ProblemDetails = {
      type: 'urn:mind-dm:error:insufficient-data',
      title: 'Data Sufficiency Intercept',
      status: 422,
      detail: 'Minimum 2 outpatient encounters required (BR-CDS-003).',
      error_code: 'ERR-CDS-003',
      correlation_id: 'req-test-trace-999',
      is_diagnostic: false,
      invalid_params: [
        { name: 'encounters.count', reason: 'Found 1 encounter; requires >= 2' },
      ],
    };

    render(<ErrorDisplay problem={sampleProblem} />);

    expect(screen.getByRole('alert')).toBeInTheDocument();
    expect(screen.getByText('Data Sufficiency Intercept')).toBeInTheDocument();
    expect(screen.getByText('ERR-CDS-003')).toBeInTheDocument();
    expect(screen.getByText(/req-test-trace-999/)).toBeInTheDocument();
    expect(screen.getByText(/encounters.count/)).toBeInTheDocument();
  });
});
