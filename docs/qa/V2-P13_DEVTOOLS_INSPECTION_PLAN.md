# MIND-DM — Chrome DevTools Inspection & Client Diagnostics Plan

**Document Identifier:** `V2-P13-DVT-01`  
**Classification:** Frontend Quality & Performance Engineering  
**Tooling:** Chrome DevTools Protocol (CDP), Puppeteer / Playwright CDP Sessions, Lighthouse CI  
**Status:** Approved  
**Date:** November 2026  

---

## 1. Overview & Inspection Objectives

The Chrome DevTools Inspection Plan provides a standardized diagnostic methodology to inspect and enforce browser-level performance, memory stability, network hygiene, and security posture on the MIND-DM web SPA.

---

## 2. DevTools Diagnostic Panels & Quality Thresholds

### 2.1 Network Panel & API Hygiene
| Diagnostic Metric | Inspection Method | Maximum Threshold / Requirement | Clinical Impact |
|:---|:---|:---:|:---|
| **Timeline Payload Size** | Network Panel -> Filter `/timeline` -> Size | $\le 500$ KB (gzipped / brotli) | Fast loading on clinic Wi-Fi |
| **API Time to First Byte (TTFB)**| Network Timing breakdown | $\le 80$ ms | Immediate doctor responsiveness |
| **Cleartext PHI in URLs** | Inspect Request URLs in filter | **Zero PHI in query strings or path** | Prevents proxy / browser history leaks |
| **Cache Headers** | Response Headers for static JS/CSS | `Cache-Control: public, max-age=31536000, immutable` | Instant return-visit load |
| **Security Response Headers** | Response Headers for `/api/*` | HSTS, CSP, `X-Content-Type-Options: nosniff` | Clickjacking & injection defense |

### 2.2 Console Panel & Error Hygiene
- **Strict Invariant:** Zero uncaught JavaScript runtime errors (`Uncaught TypeError`, `UnhandledPromiseRejection`) allowed across all user journeys.
- **Console Leak Prevention:** DevTools console filter must demonstrate **zero** `console.log()` statements outputting patient objects, medical records, or JWT credentials in production bundles. (Enforced via Terser `drop_console: true`).

### 2.3 Performance Panel & Core Web Vitals (CWV)
| Core Web Vital | Measurement Tool | Target Threshold | Rationale for Outpatient Clinics |
|:---|:---|:---:|:---|
| **First Contentful Paint (FCP)** | Performance recording | $\le 1.0$ s | Doctor perceives instant application response |
| **Largest Contentful Paint (LCP)** | Performance recording | $\le 1.8$ s | Full longitudinal chart visible within 2 seconds |
| **Interaction to Next Paint (INP)**| User interaction timeline scrubbing | $\le 150$ ms | Smooth scrubbing without UI stutter |
| **Cumulative Layout Shift (CLS)** | Layout shift trace | $\le 0.05$ | Zero accidental mis-clicks during critical actions |
| **Rendering Frame Rate** | FPS Meter overlay | $\ge 60$ fps | Fluid SVG timeline zoom and panning |

### 2.4 Memory Panel & Heap Leak Profiling
- **Leak Detection Scenario:**
  1. Record baseline heap snapshot after login.
  2. Simulate clinician navigating through 25 successive patient charts in the review queue.
  3. Force garbage collection and record comparison heap snapshot.
- **Acceptance Gate:** Heap memory growth must remain $\le 15$ MB across 25 patient cycles. Zero detached DOM nodes or lingering WebSocket / event listener subscriptions.

---

## 3. Lighthouse CI Automated Auditing Standards

Every production build is executed against Lighthouse CI with the following mandatory scoring floors:

```
+--------------------------------------------------------------+
|                    LIGHTHOUSE CI AUDIT GATES                 |
+------------------------------+-------------------------------+
| Category                     | Minimum Passing Score (0-100) |
+------------------------------+-------------------------------+
| Performance                  | >= 90                         |
| Accessibility (WCAG 2.2 AA)  | >= 95                         |
| Best Practices               | >= 95                         |
| SEO / Metadata               | >= 90                         |
+------------------------------+-------------------------------+
```

---

## 4. Automated CDP Inspection Script (`scripts/inspect_devtools.ts`)

```typescript
import { chromium } from 'playwright';

async function auditBrowserDiagnostics() {
  const browser = await chromium.launch();
  const context = await browser.newContext();
  const page = await context.newPage();

  // Create Chrome DevTools Protocol (CDP) session
  const client = await context.newCDPSession(page);
  await client.send('Network.enable');
  await client.send('Performance.enable');

  // Listen for console logs and assert zero PHI leakage
  page.on('console', msg => {
    const text = msg.text();
    if (text.match(/(patient|hba1c|glucose|bearer|token)/i)) {
      throw new Error(`SECURITY LEAK: Sensitive console log detected: ${text}`);
    }
  });

  // Navigate to Timeline and profile metrics
  await page.goto('http://localhost:3000/patients/demo-01/timeline');
  const performanceMetrics = await client.send('Performance.getMetrics');
  console.log('CDP Performance Metrics:', performanceMetrics);

  await browser.close();
}
```
