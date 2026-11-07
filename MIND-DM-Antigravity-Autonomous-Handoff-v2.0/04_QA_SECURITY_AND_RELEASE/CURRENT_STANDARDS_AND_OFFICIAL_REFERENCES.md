# Current Standards, Regulatory and Platform References

**Reference check date:** 07 November 2026. Verify every source again at the time of implementation, clinical use and release. This is an engineering reference register, not legal advice or regulatory clearance.

## Google Antigravity

- Getting started and workspace Projects: https://antigravity.google/docs/getting-started/
- Agent permissions and sandbox: https://antigravity.google/docs/permissions/
- Agent skills / workspace skill path: https://antigravity.google/docs/skills/
- Custom subagents and teamwork: https://antigravity.google/docs/subagents/
- Browser subagent / Chrome DevTools MCP: https://antigravity.google/docs/ide/browser?platform=linux

Antigravity documentation describes workspace skill files under `.agents/skills/`, subagents under `.agents/agents/`, browser actuation through Chrome DevTools MCP, and a permission system with Deny/Ask/Allow. Feature availability and plan access may change. Do not assume `/teamwork` is available; use the single-agent fallback.

## Browser automation and app security

- Playwright best practices: https://playwright.dev/docs/best-practices
- OWASP ASVS 5.0.0 stable: https://asvs.owasp.org/
- OWASP API Security: https://owasp.org/www-project-api-security/
- NIST SSDF SP 800-218 v1.1: https://csrc.nist.gov/pubs/sp/800/218/final

## Healthcare AI and clinical reporting

- IMDRF/FDA good machine learning practice overview (January 2025 final IMDRF principles): https://www.fda.gov/medical-devices/artificial-intelligence-enabled-medical-devices/good-machine-learning-practice-medical-device-development-guiding-principles
- WHO regulatory considerations on AI for health (2023): https://www.who.int/publications/i/item/9789240078871
- WHO ethics and governance of AI for health: https://www.who.int/publications/i/item/9789240037403
- TRIPOD+AI reporting guideline (BMJ 2024): https://www.bmj.com/content/385/bmj-2023-078378
- DECIDE-AI early-stage clinical evaluation reporting guideline: https://www.nature.com/articles/s41591-022-01772-9

## India regulatory and privacy references

- CDSCO final Guidance Document on Medical Device Software under MDR-2017, dated 21 July 2026: https://www.cdsco.gov.in/opencms/export/sites/CDSCO_WEB/Pdf-documents/Guidance-document-on-Medical-Device-Software-under-MDR-2017.pdf
- CDSCO public notices listing the July 2026 MDSW guidance: https://www.cdsco.gov.in/opencms/opencms/en/Latest-Public-Notices/
- MoHFW Telemedicine Practice Guidelines PDF (2020): https://www.mohfw.gov.in/pdf/Telemedicine.pdf
- DPDP Act / Rules and phased commencement: use the official MeitY/Gazette publication and re-check latest notifications at implementation time. India Code reproduced notification: https://indiacode.ecourtsindia.com/rules/enforcement-timeline-for-the-dpdp-act-e1be0965/

The DPDP commencement schedule is phased; do not treat all duties as effective on the same date. Re-check the official Gazette for amendments, clarifications or further notifications as of the actual go-live date. Privacy/legal counsel must make the final applicability determination.

## Interoperability

- HL7 FHIR R5 published specification: https://hl7.org/fhir/
- ABDM official resources and current implementation guides: https://abdm.gov.in/ (agent must find and verify current official implementation documentation before building).

FHIR R5 being a published specification does not mean a given partner or ABDM integration supports R5. Check the exact implementation guide/profile, version, sandbox, authentication, consent and partner conformance before coding an adapter.

## Use of these references

The agent must read primary documents relevant to the feature, record exact version/date, and map controls to implementation and tests. Frameworks are reference baselines; citing them is not proof of compliance. A qualified clinical, regulatory, privacy or security professional must review high-impact decisions.
