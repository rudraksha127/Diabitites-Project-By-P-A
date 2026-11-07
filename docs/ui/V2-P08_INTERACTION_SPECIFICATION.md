# MIND-DM — Clinical Interaction Specification

**Document Identifier:** `V2-P08-INT-01`  
**Version:** 1.0 (Authoritative Interaction Architecture)  
**Standard Compliance:** ISO 9241-210, Nielsen Norman Group Medical UX Guidelines  
**Status:** Approved for Frontend Implementation  

---

## 1. Timeline Canvas Interaction Mechanics

The multi-track longitudinal canvas is the central interactive hub of MIND-DM. Clinicians interact with the canvas via mouse, trackpad, and touch gestures.

### 1.1 Zooming & Time-Window Selection
- **Presets Button Group (`6m`, `12m`, `24m`, `All`):**
  - Clicking a preset smoothly interpolates the horizontal X-axis domain over **$200\text{ ms}$** using an ease-out cubic curve (`cubic-bezier(0.16, 1, 0.3, 1)`).
  - Selected preset adds query parameter: `?window=24m`.
  - Default initial load window is **24 months** (covering standard two-year longitudinal outpatient follow-ups).
- **Mouse Wheel / Trackpad Pinch:**
  - Pinch-to-zoom is supported with horizontal dampening factor ($0.05$).
  - Zoom range is bounded between minimum $3\text{ months}$ and maximum available patient history ($10\text{ years}$).

### 1.2 Hover & Data Inspection Tooltips
- **Cursor Proximity Snapping:**
  - When the cursor is within a $12\text{ px}$ radius of an observation node, the node enlarges from $r=4\text{ px}$ to $r=6\text{ px}$ with a subtle pulse ring.
- **Glance Tooltip (Hover):**
  - Appears in $<50\text{ ms}$ with zero opacity delay.
  - Displays: Test Name, Canonical Value (e.g. `8.4%`), Collection Date (`12-Oct-2026`), and Lab Source (`Dr. Lal PathLabs`).
  - Follows cursor position with vertical offset to prevent occlusion of the active node.

### 1.3 Click-to-Provenance Modal Trigger
- Clicking any plotted observation node opens the **Provenance Popover Modal** in $<100\text{ ms}$.
- Background canvas is darkened slightly with a semi-transparent frosted backdrop (`rgba(15, 23, 42, 0.4)` with `backdrop-filter: blur(2px)`).
- The popover anchors directly above the clicked node if space permits, or centers on mobile viewports.
- Pressing `Esc` or clicking outside dismisses the popover and restores keyboard focus to the clicked node.

---

## 2. 5-Tier Medication Track Micro-Interactions

```
+-----------------------------------------------------------------------------------+
| 2025                       2026                                                   |
| [--- Metformin 1000mg BD ----------------------------------------------------->]   |
| [--- Glimepiride 2mg OD ------------->]   [Gap: 42d]   [--- Glimepiride 2mg OD-->] |
+-----------------------------------------------------------------------------------+
```

1. **Refill Gap Visualization:**
   - When days between pharmacy refills exceed the previous supply by $>15\text{ days}$, the gap interval is rendered as a **dashed amber hatched pattern**.
   - Hovering over the gap reveals: *"Refill Gap: 42 Days (No dispensing recorded between 14-Jan-2026 and 25-Feb-2026). Proportion of Days Covered (PDC): 68%."*
2. **Tier Badge Tooltips:**
   - Each drug bar displays a small pill badge indicating event tier (e.g. `[Tier 2: Refill]`).
   - Clicking reveals the pharmacy dispensing metadata (batch number, pack size, dispensing date).

---

## 3. Transition Curves & Latency Budgets

| Interaction Event | Target Latency Budget | Animation / Transition Curve | User Perception |
|:---|:---:|:---|:---|
| **Timeline Preset Switch** | $< 200\text{ ms}$ | `200ms cubic-bezier(0.16, 1, 0.3, 1)` | Smooth, fluid panning |
| **Node Hover Tooltip** | $< 50\text{ ms}$ | Immediate opacity fade (`75ms ease-out`) | Instant, responsive |
| **Provenance Popover Open** | $< 100\text{ ms}$ | `150ms transform scale(0.95 -> 1.0)` | Crisp modal arrival |
| **Encounter Note Autosave** | Background ($30\text{s}$) | Debounced passive indicator ("Saved") | Unobtrusive, zero lag |
| **CDS Card Dismissal** | $< 150\text{ ms}$ | `150ms opacity 1 -> 0, height collapse` | Immediate visual clearing |

---

## 4. State Synchronization via URL Query Parameters

To support multi-monitor setups and accidental browser refreshes during consultations, all UI state is bidirectionally synchronized with URL query parameters:
- `?window=24m`: Active timeline time horizon.
- `?metric=hba1c,egfr`: Enabled trajectory tracks.
- `?prov=obs-892`: Currently open provenance popover.
- `?tab=medications`: Active lower workspace tab.

Refreshing the browser restores the exact canvas zoom level and open modal without data loss.
