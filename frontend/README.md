# MIND-DM Frontend Application

Independent React + TypeScript Single Page Application for **MIND-DM (Medication-Aware Longitudinal Diabetes Management)**.

Target Production Host: **Vercel** (`Root Directory: frontend`)  
Framework: **React 18 + Vite + TypeScript + Tailwind CSS**  
Statutory Classification: **Non-Device Clinical Decision Support (US FDA 520(o) / CDSCO MDR 2017)**

---

## 1. Directory Structure

```text
frontend/
├── dist/                      # Production build output
├── public/                    # Static assets
├── src/
│   ├── app/                   # Root application entry and router contract
│   │   ├── App.tsx
│   │   └── routes.ts
│   ├── components/            # Shared, reusable UI widgets and legacy enterprise consoles
│   │   ├── admin/             # System and model telemetry
│   │   ├── clinical/          # Disposition and review modals
│   │   ├── dashboard/         # Clinician summary & pre-visit modal
│   │   ├── diarisk/           # DiaRisk AI clinical dashboard, charts & patient cards
│   │   ├── inference/         # Model status dashboards
│   │   ├── interop/           # ABDM & FHIR R4 consoles
│   │   ├── medication/        # Medication ledger & import wizards
│   │   ├── patient/           # Patient registry & timeline views
│   │   ├── portal/            # Patient engagement portal
│   │   └── ui/                # Base design system components (Button, Badge, Card, etc.)
│   ├── features/              # Modular domain feature slices
│   │   ├── workflow/          # 8-Stage Research & ML Pipeline Journey (/workflow)
│   │   ├── patients/          # 8-Section Patient Workspace & Switcher (/patients)
│   │   ├── overview/          # Domain overview re-exports
│   │   ├── health-timeline/   # Continuous glycemic & HbA1c trajectory
│   │   ├── medication-response/# Adherence, drug transitions & response trend
│   │   ├── risk-prediction/   # Calibrated 7/30-day escalation & TreeSHAP drivers
│   │   ├── early-warnings/    # Adverse clinical trend alerts
│   │   ├── data-quality/      # Completeness, noise audit & diet phenotype
│   │   ├── complication-risk/ # Multi-organ risk projections
│   │   └── care-plan/         # Personalized care actions, SOAP notes & WhatsApp handout
│   ├── services/              # API and client adapters
│   │   └── api/
│   │       ├── client.ts      # VITE_API_BASE_URL aware fetch wrapper
│   │       ├── endpoints.ts   # Backend REST route definitions
│   │       └── types.ts       # Shared TypeScript API schema contracts
│   ├── routes/                # Route constants
│   ├── tests/                 # Vitest component and unit test suites
│   ├── App.tsx                # Main application component with tab/route state
│   ├── main.tsx               # DOM mount point
│   └── vite-env.d.ts          # Vite environment type declarations
├── .env.example               # Template environment configuration
├── package.json               # Node.js dependencies and scripts
├── tsconfig.json              # TypeScript compilation rules
├── vercel.json                # Vercel SPA routing rewrites & security headers
└── vite.config.ts             # Vite build and test configuration
```

---

## 2. Environment Configuration

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

| Variable | Type | Default | Description |
|---|---|---|---|
| `VITE_API_BASE_URL` | string (URL) | `http://localhost:8000` | Backend API URL (points to deployed Render service in production) |
| `VITE_APP_ENV` | string | `production` | Deployment environment identifier |
| `VITE_ENABLE_ANALYTICS` | boolean | `false` | Enable client-side telemetry |
| `VITE_DEFAULT_TENANT_ID` | string | `org-apollo-delhi` | Default multi-tenant clinical identifier |

---

## 3. Local Development

```bash
# Install dependencies
npm install

# Run development server
npm run dev

# Run Vitest test suite
npm test

# Build production bundle
npm run build

# Preview production build locally
npm run preview
```

---

## 4. Vercel Deployment Settings

When configuring your project in Vercel:

- **Framework Preset**: `Vite`
- **Root Directory**: `frontend`
- **Build Command**: `npm run build`
- **Output Directory**: `dist`
- **Install Command**: `npm install`

### Environment Variables on Vercel:
Add `VITE_API_BASE_URL` with your Render backend URL (e.g. `https://mind-dm-api.onrender.com`).

---

## 5. Security & Regulatory Compliance

- All API calls and client views display the mandatory Non-Device CDS notification pursuant to **US FDA 520(o)** and **CDSCO Medical Device Rules 2017**.
- Security headers configured in `vercel.json`:
  - `X-Frame-Options: DENY`
  - `X-Content-Type-Options: nosniff`
  - `Referrer-Policy: strict-origin-when-cross-origin`
  - `Permissions-Policy: camera=(), microphone=(), geolocation=()`
