# MIND-DM — Frontend Engineering & Design Handoff

**Document Identifier:** `V2-P08-HND-01`  
**Version:** 1.0 (Engineering Architecture Specification)  
**Target Audience:** Senior Frontend Engineers, Full-Stack Developers, QA Automation Engineers  
**Status:** Approved for Implementation  

---

## 1. Technical Stack & Implementation Constraints

The MIND-DM frontend architecture is designed for maximum runtime performance, zero layout shift (CLS $<0.05$), and rock-solid medical reliability.

### Core Stack Requirements
- **Framework:** React 18+ with TypeScript (Strict Mode enabled).
- **Styling:** Tailwind CSS v4 using semantic utility tokens (`var(--color-brand-primary)`).
- **Data Visualization Canvas:** Lightweight SVG rendering with pure CSS transitions (or HTML5 Canvas with OffscreenCanvas for $>500$ points). Heavy, bloated charting libraries (e.g. Chart.js, Highcharts) are strictly avoided.
- **State Management:** URL search parameters (`useSearchParams`) as primary state anchor for navigation, filters, and zoom windows; React Query (`@tanstack/react-query`) for API caching and deduplication.
- **Form Handling & Validation:** React Hook Form with Zod schemas enforcing physiological bounds.

---

## 2. Component Hierarchy & Module Breakdown

```
<AppShell>
  ├── <HeaderShell>
  │     ├── <ClinicLogo />
  │     ├── <GlobalPatientSearch /> (Cmd+K Modal)
  │     ├── <TenantSwitcher />
  │     └── <UserProfileMenu />
  │
  └── <PatientLongitudinalWorkspace>
        ├── <PatientHeaderBanner />
        │     └── <DemographicChips /> (Age, Sex, YOB, Masked Phone, BMI)
        │
        ├── <GlanceableSummaryHeader>
        │     ├── <GlanceMetricCard metric="hba1c" />
        │     ├── <GlanceMetricCard metric="egfr" />
        │     ├── <GlanceMetricCard metric="bp" />
        │     └── <GlanceMetricCard metric="adherence_pdc" />
        │
        ├── <TrajectoryWorkspace>
        │     ├── <TimeWindowControls /> (6m, 12m, 24m, All)
        │     ├── <LongitudinalCanvas /> (SVG Multi-Track Plot)
        │     │     ├── <HbA1cTrackLine />
        │     │     ├── <eGFRTrackLine />
        │     │     ├── <ConformalPredictionBand /> (Tier 2 Assistive)
        │     │     └── <MedicationSwimlanes /> (5-Tier Bars & Refill Gaps)
        │     └── <ProvenanceModal /> (Click-to-provenance popover)
        │
        ├── <CdsWarningCard /> (Tier 2 Assistive Warning with Watermark)
        │
        └── <ConsultationActionDrawer>
              ├── <EncounterImpressionEditor />
              ├── <FollowUpOrderSection />
              └── <SignEncounterButton />
```

---

## 3. High-Density CSS Grid Layout Implementation

The consultation workspace uses a responsive CSS Grid that seamlessly adapts from desktop clinical workstations to tablets:

```html
<!-- High-Density Clinical Grid (Desktop & Tablet) -->
<div class="min-h-screen bg-slate-50 text-slate-900 flex flex-col font-sans">
  <!-- Sticky Clinical Header -->
  <header class="h-14 bg-white border-b border-slate-200 px-6 flex items-center justify-between sticky top-0 z-30">
    <!-- Shell Controls -->
  </header>

  <!-- Main Patient Workspace -->
  <main class="flex-1 max-w-7xl w-full mx-auto p-4 sm:p-6 grid grid-cols-1 lg:grid-cols-12 gap-6">
    <!-- Left Column (8 cols on desktop): Longitudinal Canvas & Summaries -->
    <section class="lg:col-span-8 flex flex-col gap-6">
      <!-- 4-Card Glanceable Grid -->
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <!-- Metric Cards -->
      </div>

      <!-- Interactive Timeline Canvas -->
      <div class="bg-white rounded-lg border border-slate-200 shadow-sm p-4 flex flex-col">
        <!-- Canvas Header & Presets -->
        <!-- SVG Trajectory Plot -->
        <!-- Medication Swimlanes -->
      </div>

      <!-- CDS Warning Card (When Active) -->
      <div class="cds-warning-container">
        <!-- Conformal Alert -->
      </div>
    </section>

    <!-- Right Column (4 cols on desktop): Consultation Notes & Orders -->
    <aside class="lg:col-span-4 bg-white rounded-lg border border-slate-200 shadow-sm p-4 flex flex-col">
      <!-- Active Encounter Documentation -->
    </aside>
  </main>

  <!-- Permanent Statutory Footer -->
  <footer class="h-8 bg-slate-100 border-t border-slate-200 px-6 flex items-center justify-center text-xs text-slate-500">
    <span>Informational Decision Support Only. Treat the Patient, Not the Prediction. Not an autonomous diagnostic device.</span>
  </footer>
</div>
```

---

## 4. Engineering Verification & QA Handoff Checklist

- [ ] **Zero Decorative Deception:** Every clickable card, button, and node has an explicit action or disabled tooltip.
- [ ] **Tabular Figures:** Numbers in tables and metric cards use `tabular-nums` CSS.
- [ ] **Contrast Ratios:** All text elements exceed $4.5:1$ contrast against their immediate background.
- [ ] **Screen Reader Parity:** Off-screen ARIA tables mirror all data points rendered in the SVG trajectory canvas.
- [ ] **Statutory Watermark:** The regulatory footer is permanently rendered and cannot be obscured.
- [ ] **Test IDs:** All elements have unique `data-testid` attributes conforming to `V2-P07_TEST_ID_AND_AUTOMATION_STRATEGY.md`.
