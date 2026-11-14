# Frontend Architecture

## Overview

The frontend is a **React 18 + TypeScript** single-page application built with **Vite**, styled with **Tailwind CSS**, and deployed to **Vercel**.

## Design Principles

1. **Feature-Based Architecture**: Colocate components, hooks, types per feature
2. **Component Composition**: Small, reusable primitives → feature components → pages
3. **Type Safety**: End-to-end TypeScript with auto-generated API types
4. **Performance**: Code splitting, lazy loading, memoization
5. **Accessibility**: WCAG 2.1 AA, semantic HTML, keyboard navigation
6. **Clinician-First UX**: Information density, scanability, action-oriented

## Application Structure

```
frontend/src/
├── app/                    # Application shell
│   ├── App.tsx             # Root component, providers, routing
│   ├── routes/             # Route definitions, lazy loading
│   ├── navigation/         # Navigation configuration
│   └── providers/          # Context providers (Auth, Theme, Patient)
├── components/             # Shared UI components (not feature-specific)
│   ├── ui/                 # Primitives (Button, Input, Card, Badge, Modal)
│   ├── layout/             # PageLayout, Header, Sidebar, Breadcrumbs
│   ├── charts/             # GlucoseChart, RiskGauge, TrendLine, Sparkline
│   ├── cards/              # PatientCard, MetricCard, AlertCard, SummaryCard
│   ├── tables/             # DataTable, MedicationLedgerTable, SortableTable
│   └── feedback/           # Toast, LoadingSpinner, EmptyState, ErrorBoundary
├── features/               # Feature modules (colocated)
│   ├── workflow/           # Research workflow visualization
│   │   ├── components/
│   │   ├── pages/
│   │   └── README.md
│   ├── patients/           # Patient registry, directory, workspace
│   │   ├── components/
│   │   ├── pages/
│   │   └── README.md
│   ├── overview/           # Patient overview page
│   ├── health-timeline/    # Longitudinal timeline
│   ├── medication-response/ # Medication ledger, adherence, response
│   ├── risk-prediction/    # Risk scores, explanations, uncertainty
│   ├── early-warnings/     # Alert list, evidence review
│   ├── data-quality/       # Quality reports, missingness visualization
│   ├── complication-risk/  # CVD, kidney, eye risk (future)
│   └── care-plan/          # Monitoring tasks, follow-up tracking
├── services/               # External communication
│   ├── api/                # Auto-generated API client (OpenAPI)
│   ├── inference/          # Risk polling, WebSocket for real-time alerts
│   └── patient-data/       # Patient data fetching, caching, invalidation
├── hooks/                  # Custom React hooks
│   ├── usePatient.ts       # Current patient context
│   ├── useAuth.ts          # Authentication state
│   ├── useApi.ts           # API client with error handling
│   ├── usePolling.ts       # Configurable polling hook
│   └── useWebSocket.ts     # WebSocket connection management
├── context/                # React Context providers
│   ├── AuthContext.tsx     # User, tokens, permissions
│   ├── PatientContext.tsx  # Current patient, workspace state
│   └── ThemeContext.tsx    # Dark/light mode, design tokens
├── types/                  # TypeScript interfaces
│   ├── api.ts              # Auto-generated from OpenAPI
│   ├── clinical.ts         # Clinical domain types
│   ├── ui.ts               # UI-specific types
│   └── index.ts            # Re-exports
├── utils/                  # Pure utility functions
│   ├── formatters.ts       # Date, number, glucose formatting
│   ├── validators.ts       # Form validation schemas (Zod)
│   ├── helpers.ts          # General helpers
│   └── constants.ts        # Enums, lookup tables
├── constants/              # Application constants
│   ├── routes.ts           # Route paths, parameters
│   ├── colors.ts           # Semantic color mappings
│   └── config.ts           # Feature flags, limits
├── styles/                 # Global styles
│   ├── index.css           # Tailwind imports, globals
│   ├── tokens.css          # Design tokens (CSS custom properties)
│   └── components.css      # Component-specific overrides
└── assets/                 # Static assets
    ├── images/
    ├── icons/
    └── fonts/
```

## Routing & Navigation

### Route Structure
```
/                           → Redirect to /patients
/patients                   → PatientDirectoryPage (list)
/patients/:id               → PatientWorkspaceLayout (shell)
/patients/:id/overview      → OverviewPage (default tab)
/patients/:id/timeline      → HealthTimelinePage
/patients/:id/medications   → MedicationResponsePage
/patients/:id/risk          → RiskPredictionPage
/patients/:id/alerts        → EarlyWarningsPage
/patients/:id/quality       → DataQualityPage
/patients/:id/complications → ComplicationRiskPage (future)
/patients/:id/care-plan     → CarePlanPage
/workflow                   → WorkflowPage (research view)
/settings                   → SettingsPage
/login                      → LoginPage
```

### Route Protection
```typescript
// frontend/src/app/routes/protectedRoutes.tsx
const ProtectedRoute = ({ children, requiredRoles }) => {
  const { user, loading } = useAuth();
  const location = useLocation();
  
  if (loading) return <LoadingSpinner />;
  if (!user) return <Navigate to="/login" state={{ from: location }} replace />;
  if (requiredRoles && !requiredRoles.includes(user.role)) {
    return <Navigate to="/unauthorized" replace />;
  }
  return <>{children}</>;
};
```

### Deep Linking (Vercel SPA)
```json
// frontend/vercel.json
{
  "rewrites": [
    { "source": "/(.*)", "destination": "/index.html" }
  ],
  "headers": [
    {
      "source": "/assets/(.*)",
      "headers": [{ "key": "Cache-Control", "value": "public, max-age=31536000, immutable" }]
    }
  ]
}
```

## State Management

### Context Hierarchy
```
AppProviders (AuthProvider, ThemeProvider, QueryClientProvider)
  └── PatientProvider (current patient, workspace actions)
       └── Feature Components
```

### Server State (TanStack Query)
```typescript
// frontend/src/services/api/patientApi.ts
export const patientKeys = {
  all: ['patients'] as const,
  list: (filters: PatientFilters) => [...patientKeys.all, 'list', filters] as const,
  detail: (id: string) => [...patientKeys.all, 'detail', id] as const,
  timeline: (id: string, params: TimelineParams) => [...patientKeys.detail(id), 'timeline', params] as const,
  risk: (id: string, horizon: number) => [...patientKeys.detail(id), 'risk', horizon] as const,
};

// Usage in components
const { data, isLoading, error } = useQuery({
  queryKey: patientKeys.risk(patientId, 30),
  queryFn: () => riskApi.getRiskEstimate(patientId, 30),
  staleTime: 5 * 60 * 1000, // 5 minutes
  refetchInterval: 30 * 1000, // Poll every 30s for risk
});
```

### Client State (React Context + useReducer)
```typescript
// frontend/src/context/PatientContext.tsx
interface PatientState {
  currentPatient: Patient | null;
  workspaceTab: WorkspaceTab;
  filters: PatientFilters;
}

type PatientAction =
  | { type: 'SET_PATIENT'; payload: Patient }
  | { type: 'SET_TAB'; payload: WorkspaceTab }
  | { type: 'SET_FILTERS'; payload: Partial<PatientFilters> };

const patientReducer = (state: PatientState, action: PatientAction): PatientState => {
  switch (action.type) {
    case 'SET_PATIENT': return { ...state, currentPatient: action.payload };
    case 'SET_TAB': return { ...state, workspaceTab: action.payload };
    case 'SET_FILTERS': return { ...state, filters: { ...state.filters, ...action.payload } };
  }
};
```

## Component Patterns

### Primitive Components (ui/)
```typescript
// frontend/src/components/ui/Button.tsx
interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  loading?: boolean;
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ variant = 'primary', size = 'md', loading, children, className, disabled, ...props }, ref) => {
    const base = 'inline-flex items-center justify-center font-medium rounded-lg transition-colors focus:outline-none focus:ring-2 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed';
    const variants = {
      primary: 'bg-primary-600 text-white hover:bg-primary-700 focus:ring-primary-500',
      secondary: 'bg-gray-100 text-gray-900 hover:bg-gray-200 focus:ring-gray-500',
      outline: 'border-2 border-gray-300 text-gray-700 hover:bg-gray-50 focus:ring-gray-500',
      ghost: 'text-gray-600 hover:bg-gray-100 focus:ring-gray-500',
      danger: 'bg-red-600 text-white hover:bg-red-700 focus:ring-red-500',
    };
    const sizes = {
      sm: 'px-3 py-1.5 text-sm gap-1.5',
      md: 'px-4 py-2 text-base gap-2',
      lg: 'px-6 py-3 text-lg gap-2.5',
    };
    
    return (
      <button
        ref={ref}
        className={cn(base, variants[variant], sizes[size], className)}
        disabled={disabled || loading}
        {...props}
      >
        {loading && <Spinner className="h-4 w-4" />}
        {children}
      </button>
    );
  }
);
Button.displayName = 'Button';
```

### Feature Components
```typescript
// frontend/src/features/risk-prediction/components/RiskScoreCard.tsx
interface RiskScoreCardProps {
  risk: TargetRisk;
  horizon: number;
  onDrillDown?: (target: string) => void;
}

export const RiskScoreCard = ({ risk, horizon, onDrillDown }: RiskScoreCardProps) => {
  const { risk_score, confidence_interval, prediction_set, abstained, key_drivers } = risk;
  const level = getRiskLevel(risk_score);
  
  if (abstained) {
    return <InsufficientDataCard reason={risk.abstention_reason} />;
  }
  
  return (
    <MetricCard
      title={`${horizon}-Day ${risk.target.replace('_', ' ')} Risk`}
      value={`${(risk_score * 100).toFixed(1)}%`}
      trend={getTrend(risk_score)}
      confidence={confidence_interval}
      predictionSet={prediction_set}
      drivers={key_drivers}
      onClick={() => onDrillDown?.(risk.target)}
    />
  );
};
```

### Chart Components
```typescript
// frontend/src/components/charts/GlucoseChart.tsx
interface GlucoseChartProps {
  observations: GlucoseObservation[];
  medicationEvents: MedicationEvent[];
  alerts: Alert[];
  timeRange: TimeRange;
  onTimeRangeChange: (range: TimeRange) => void;
}

export const GlucoseChart = ({ observations, medicationEvents, alerts, timeRange, onTimeRangeChange }: GlucoseChartProps) => {
  // Uses recharts or uPlot for performance
  // Layers: glucose line, medication markers, alert bands, target range
  // Interactive: zoom, pan, hover tooltip, click for detail
};
```

## API Integration

### Auto-Generated Client
```bash
# Generate from backend OpenAPI spec
npx openapi-typescript http://localhost:8000/api/v1/openapi.json -o frontend/src/types/api.ts
```

### Typed API Service
```typescript
// frontend/src/services/api/riskApi.ts
import { apiClient } from './client';
import type { paths } from '../../types/api';

type RiskEstimate = paths['/api/v1/patients/{patient_id}/risk']['get']['responses']['200']['content']['application/json'];

export const riskApi = {
  getRiskEstimate: (patientId: string, horizon: number) =>
    apiClient.get<RiskEstimate>(`/patients/${patientId}/risk`, { params: { horizon } }),
  
  getAlerts: (patientId: string, status?: AlertStatus) =>
    apiClient.get<Alert[]>(`/patients/${patientId}/alerts`, { params: { status } }),
  
  acknowledgeAlert: (alertId: string, action: AlertAction) =>
    apiClient.post(`/alerts/${alertId}/acknowledge`, { action }),
};
```

### Real-Time Updates (WebSocket)
```typescript
// frontend/src/services/inference/alertSocket.ts
export const useAlertSocket = (patientId: string, onAlert: (alert: Alert) => void) => {
  useEffect(() => {
    const ws = new WebSocket(`${WS_BASE_URL}/api/v1/patients/${patientId}/alerts/stream`);
    ws.onmessage = (event) => {
      const alert = JSON.parse(event.data) as Alert;
      onAlert(alert);
    };
    return () => ws.close();
  }, [patientId, onAlert]);
};
```

## Design System

### Design Tokens (CSS Custom Properties)
```css
/* frontend/src/styles/tokens.css */
:root {
  /* Colors - Semantic */
  --color-primary: #2563eb;
  --color-primary-hover: #1d4ed8;
  --color-success: #059669;
  --color-warning: #d97706;
  --color-danger: #dc2626;
  --color-info: #0891b2;
  
  /* Clinical Colors */
  --color-glucose-normal: #16a34a;
  --color-glucose-high: #ea580c;
  --color-glucose-low: #dc2626;
  --color-glucose-very-low: #991b1b;
  
  /* Risk Levels */
  --color-risk-low: #16a34a;
  --color-risk-moderate: #d97706;
  --color-risk-high: #ea580c;
  --color-risk-critical: #dc2626;
  
  /* Spacing */
  --space-1: 0.25rem;
  --space-2: 0.5rem;
  --space-3: 0.75rem;
  --space-4: 1rem;
  --space-5: 1.25rem;
  --space-6: 1.5rem;
  --space-8: 2rem;
  
  /* Typography */
  --font-sans: 'Inter', system-ui, sans-serif;
  --font-mono: 'JetBrains Mono', monospace;
  --text-xs: 0.75rem;
  --text-sm: 0.875rem;
  --text-base: 1rem;
  --text-lg: 1.125rem;
  --text-xl: 1.25rem;
  --text-2xl: 1.5rem;
  
  /* Shadows */
  --shadow-sm: 0 1px 2px 0 rgb(0 0 0 / 0.05);
  --shadow-md: 0 4px 6px -1px rgb(0 0 0 / 0.1);
  --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.1);
  
  /* Border Radius */
  --radius-sm: 0.25rem;
  --radius-md: 0.375rem;
  --radius-lg: 0.5rem;
  --radius-xl: 0.75rem;
  --radius-full: 9999px;
}
```

### Tailwind Integration
```javascript
// frontend/tailwind.config.js
module.exports = {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: 'var(--color-primary)',
        'primary-hover': 'var(--color-primary-hover)',
        success: 'var(--color-success)',
        warning: 'var(--color-warning)',
        danger: 'var(--color-danger)',
        glucose: {
          normal: 'var(--color-glucose-normal)',
          high: 'var(--color-glucose-high)',
          low: 'var(--color-glucose-low)',
          'very-low': 'var(--color-glucose-very-low)',
        },
        risk: {
          low: 'var(--color-risk-low)',
          moderate: 'var(--color-risk-moderate)',
          high: 'var(--color-risk-high)',
          critical: 'var(--color-risk-critical)',
        },
      },
      fontFamily: {
        sans: ['var(--font-sans)'],
        mono: ['var(--font-mono)'],
      },
      spacing: {
        1: 'var(--space-1)',
        2: 'var(--space-2)',
        // ...
      },
    },
  },
  plugins: [],
};
```

## Performance Optimization

### Code Splitting
```typescript
// frontend/src/app/routes/routes.tsx
const PatientWorkspace = lazy(() => import('../features/patients/pages/PatientWorkspacePage'));
const OverviewPage = lazy(() => import('../features/overview/OverviewPage'));
const HealthTimelinePage = lazy(() => import('../features/health-timeline/HealthTimelinePage'));
// ...

<Suspense fallback={<PageSkeleton />}>
  <Routes>
    <Route path="/patients/:id" element={<PatientWorkspace />}>
      <Route index element={<OverviewPage />} />
      <Route path="timeline" element={<HealthTimelinePage />} />
      // ...
    </Route>
  </Routes>
</Suspense>
```

### Memoization
```typescript
// Expensive computations
const glucoseStats = useMemo(() => 
  computeGlucoseStatistics(observations), 
  [observations]
);

// Stable callbacks
const handleAlertAction = useCallback((alertId: string, action: AlertAction) => {
  alertApi.acknowledgeAlert(alertId, action);
}, []);
```

### Virtualization (Large Lists)
```typescript
// frontend/src/components/tables/VirtualizedDataTable.tsx
import { useVirtualizer } from '@tanstack/react-virtual';

const parentRef = useRef<HTMLDivElement>(null);
const virtualizer = useVirtualizer({
  count: data.length,
  getScrollElement: () => parentRef.current,
  estimateSize: () => 48,
  overscan: 5,
});
```

## Testing

### Unit Tests (Vitest + React Testing Library)
```typescript
// frontend/src/features/risk-prediction/components/RiskScoreCard.test.tsx
import { render, screen } from '@testing-library/react';
import { RiskScoreCard } from './RiskScoreCard';

test('displays risk score with confidence interval', () => {
  render(<RiskScoreCard risk={mockRisk} horizon={30} />);
  expect(screen.getByText('42.5%')).toBeInTheDocument();
  expect(screen.getByText('95% CI: 38.2% - 46.8%')).toBeInTheDocument();
});

test('shows insufficient data state when abstained', () => {
  render(<RiskScoreCard risk={{ ...mockRisk, abstained: true, abstention_reason: 'Insufficient CGM data' }} horizon={30} />);
  expect(screen.getByText('Insufficient Data')).toBeInTheDocument();
  expect(screen.getByText('Insufficient CGM data')).toBeInTheDocument();
});
```

### E2E Tests (Playwright)
```typescript
// frontend/e2e/04_risk_prediction.spec.ts
test('clinician can view risk prediction and acknowledge alert', async ({ page }) => {
  await page.goto('/patients/123/risk');
  await expect(page.locator('[data-testid="risk-score-hypoglycemia"]')).toContainText('42.5%');
  
  await page.goto('/patients/123/alerts');
  await expect(page.locator('[data-testid="alert-456"]')).toBeVisible();
  
  await page.click('[data-testid="alert-456-acknowledge"]');
  await expect(page.locator('[data-testid="alert-456"]')).toHaveClass(/acknowledged/);
});
```

## Accessibility

### Semantic HTML
- `<nav>`, `<main>`, `<section>`, `<article>`, `<aside>` for page structure
- `<table>` with `<thead>`, `<tbody>`, `<th scope="col">` for data tables
- `<button>` for actions, `<a>` for navigation

### ARIA
- `aria-label`, `aria-labelledby`, `aria-describedby` for complex components
- `role="alert"` for live notifications
- `aria-expanded`, `aria-controls` for expandable sections

### Keyboard Navigation
- Focus visible outlines on all interactive elements
- Logical tab order matching visual order
- Escape to close modals/dropdowns
- Arrow keys for menu navigation

### Color Contrast
- All text meets WCAG AA (4.5:1 normal, 3:1 large)
- Semantic colors (risk levels) tested for colorblind safety
- Never rely on color alone for meaning (icons + text)

## Build & Deployment

### Build Command
```bash
npm run build
# → tsc && vite build
# → outputs to dist/
```

### Vercel Configuration
```json
// frontend/vercel.json
{
  "buildCommand": "npm run build",
  "outputDirectory": "dist",
  "framework": "vite",
  "rewrites": [{ "source": "/(.*)", "destination": "/index.html" }],
  "env": {
    "VITE_API_BASE_URL": "@mind-dm-api-url"
  },
  "headers": [
    {
      "source": "/assets/(.*)",
      "headers": [{ "key": "Cache-Control", "value": "public, max-age=31536000, immutable" }]
    }
  ]
}
```

### Environment Variables
| Variable | Description | Required |
|----------|-------------|----------|
| `VITE_API_BASE_URL` | Backend API base URL | Yes |
| `VITE_WS_BASE_URL` | WebSocket base URL | Yes |
| `VITE_SENTRY_DSN` | Error tracking | Optional |
| `VITE_FEATURE_FLAGS` | JSON feature flags | Optional |

---

## Future Considerations

1. **PWA**: Service worker for offline-first patient data
2. **React Native**: Shared components for mobile app
3. **Micro-frontends**: Module federation for team scaling
4. **Storybook**: Component documentation and visual testing
5. **Chromatic**: Visual regression testing