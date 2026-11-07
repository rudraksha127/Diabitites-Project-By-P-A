# Human Approval Boundaries — MIND-DM

This file is the explicit contract between autonomous coding and decisions that require a responsible human/institution.

| Action | Agent may do autonomously | Human approval required |
|---|---|---|
| Repository inspection and code changes | Yes, within workspace; preserve user work | Destructive deletion or overwriting legacy data |
| Unit/integration/E2E/security tests | Yes, using synthetic data and approved test environments | Tests against live clinical systems or patient identities |
| Public research | Yes, verify citations and licenses | Restricted/gated access, account acceptance, institutional data-use conditions |
| Dataset acquisition | Public downloads only where license/terms clearly permit | Gated, restricted or patient-level data; unclear terms |
| Data processing | Synthetic/public data with rights recorded | Identifiable patient records without approvals |
| Clinical target/threshold proposals | Research and draft alternatives | Clinician/statistician protocol sign-off |
| AI model training | Approved research datasets; research mode | Clinical use or a claim of clinical validation |
| Patient/clinician UI | Build with simulated data | Activate AI outputs/alerts for real patients |
| Privacy/security design | Implement standard controls | Final legal interpretation, DPO/counsel acceptance where required |
| CDSCO/regulatory analysis | Research and prepare assessment dossier | Formal classification advice, applications and regulatory representations |
| Local Docker and CI | Yes | None, unless destructive/paid action |
| Staging deployment | Yes, if safe credentials/permissions provided and no PHI | New paid resources or external public exposure requiring owner authority |
| Production deployment | Prepare pipeline, manifests, runbooks and rehearsed rollback | Domain/DNS, paid infrastructure, production secrets, live data or patient-facing clinical activation |
| External APIs | Build mocks/adapters and tests | Credentials, patient-data transmission and contracts |
| Backup/restore | Run on non-production synthetic data | Restore or delete real production data |
| Marketing claims/publication | Draft evidence-grounded copy | Claims of clinical efficacy, novelty, clearance, partnerships or publication submission |

## How to handle a human-only gate

The agent must not simply stop the whole mission. It should:
1. mark the affected work `BLOCKED-HUMAN`;
2. state the precise decision and why it requires human authority;
3. identify the approver role (clinician, statistician, institution/ethics committee, privacy/legal counsel, product owner, cloud/account owner);
4. list the evidence required and the safest recommendation;
5. continue independent engineering on synthetic data, local/staging or mock integrations;
6. maintain a clear boundary so the blocked capability cannot be accidentally activated.

## Absolutely prohibited

- Asking the user to paste passwords, API keys, cloud credentials, patient lists or secret values into the agent prompt.
- Using real patient data in an external LLM/browser/subagent without an approved data-processing agreement and explicit institutional authorization.
- Disabling audit/security, bypassing licensing or ethics approval, or suppressing a clinically meaningful uncertainty state to make a demo look successful.
- Treating a clinical disclaimer as a substitute for regulatory analysis.
- Publishing unsupported claims about model performance or clinical benefit.
