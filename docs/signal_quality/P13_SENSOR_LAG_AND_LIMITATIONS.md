# P13: Sensor Physiological Lag & Measurement Limitations
**MIND-DM — Medication-Aware Longitudinal Diabetes Management System**
*Principal Biomedical Signal Processing Scientist & Physiological Modeling Specialist*

---

## 1. Physiological Compartments & Transport Delay

Continuous glucose monitoring devices do **not** measure intravascular blood glucose; they measure glucose concentration in the subcutaneous interstitial fluid (ISF).

```
Capillary Intravascular Blood  ======(Endothelial Transport)=====>  Subcutaneous Interstitial Fluid (ISF)
       [C_b(t)]                                                                 [C_isf(t)]
                                                                                     │
                                                                           (Enzyme Reaction &
                                                                            Diffusion through membrane)
                                                                                     │
                                                                                     v
                                                                           Sensor Working Electrode
                                                                                     │
                                                                           (Hardware Filter & ADC)
                                                                                     │
                                                                                     v
                                                                           Reported CGM Reading [y(t)]
```

### Delay Components Breakdown:
1. **Endothelial Physiological Transport Delay ($\tau_{\text{phys}} \approx 4 - 10\text{ minutes}$):** Time required for glucose to diffuse across capillary endothelial walls into interstitial space. Driven by blood flow rate, tissue perfusion, and concentration gradients.
2. **Sensor Electrochemical Reaction Time ($\tau_{\text{sensor}} \approx 1 - 2\text{ minutes}$):** Glucose oxidase reaction kinetics and electron transfer to electrode.
3. **Internal Device Signal Processing Delay ($\tau_{\text{device}} \approx 2 - 5\text{ minutes}$):** Proprietary digital finite impulse response (FIR) or moving-average smoothing implemented by sensor manufacturers (e.g. Abbott, Dexcom) to mitigate raw high-frequency noise.

Total observable latency between intravascular blood glucose and sensor output:
$$\tau_{\text{total}} = \tau_{\text{phys}} + \tau_{\text{sensor}} + \tau_{\text{device}} \approx 7 - 15\text{ minutes}$$

---

## 2. Dynamic Asymmetry: Rising vs Falling Trajectories

Physiological transport between blood and interstitial fluid is non-linear and direction-dependent:
- **During Rapid Glycemic Rise (Postprandial):** High capillary blood flow and steep intravascular-to-interstitial concentration gradients drive relatively rapid interstitial equilibration ($\tau_{\text{phys}} \approx 4 - 6\text{ minutes}$).
- **During Rapid Glycemic Decline (Post-Insulin / Exercise):** Peripheral glucose uptake by skeletal muscle and adipose tissue accelerates local interstitial glucose depletion. When blood glucose drops sharply, the relative clearance rate differs, and systemic counter-regulatory vasoconstriction can prolong apparent sensor lag ($\tau_{\text{phys}} \approx 8 - 14\text{ minutes}$).

Treating rising and falling delay as symmetric or applying a static time-shift $\Delta t = -10\text{ minutes}$ introduces severe distortion into glycemic velocity calculations.

---

## 3. Methodological Boundaries: What We Do NOT Do in P13

To preserve scientific integrity:
1. **No Arbitrary Fixed Time-Shifts:** The engine does not shift timestamps backward by an assumed 8 or 10 minutes.
2. **No Deconvolution Without Reference:** Deconvolution of ISF to blood glucose requires a parameterized two-compartment model calibrated against dense venous blood samples. Because Shanghai CGM lacks dense venous references, mathematical deconvolution would be ungrounded fabrication.
3. **No False Blood Glucose Claims:** All values are explicitly documented and handled as subcutaneous interstitial glucose (`glucose_canonical_value` in mg/dL), never reported as venous blood glucose.
4. **Preserved Raw Provenance:** The raw reading timestamp and original value remain untouched.
