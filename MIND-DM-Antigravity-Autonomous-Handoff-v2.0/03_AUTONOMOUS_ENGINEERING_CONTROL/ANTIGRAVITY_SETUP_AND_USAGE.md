# Google Antigravity Setup and Usage — MIND-DM

## Workspace

Open the existing MIND-DM repository root as the Antigravity Project and ensure the handoff folder is inside or attached to the same project. If there are multiple repositories (e.g. separate frontend/backend), add each repository as a folder to the same Project only if they form the same product workspace and their access should be shared.

Official getting-started docs describe Projects as defining repository boundaries, file scopes and security permissions: https://antigravity.google/docs/getting-started/

## Recommended permission posture

- Use **Default** permission preset, or **Auto** only if you understand its sandbox behavior and still retain Ask/Deny for sensitive actions.
- Never use unrestricted/Turbo for this healthcare workspace.
- Keep production secrets outside the workspace. Give the agent only scoped secret-manager access when required and approved.
- Web/MCP actions may require explicit permission. Approve only appropriate official documentation and trusted sources.
- Do not allow broad file-system access to the user's home directory.

Official permissions docs describe `Deny`, `Ask` and `Allow`, with `Deny` taking precedence, and detail workspace-only defaults and sandboxed execution: https://antigravity.google/docs/permissions/

## Skills and subagents

The package includes an Antigravity workspace skill under `.agents/skills/` and custom agent role files under `.agents/agents/`. Official docs say workspace skills can live under `<workspace-root>/.agents/skills/`, and custom agents under `.agents/agents/`. Check the currently installed Antigravity build for feature availability.

Skills: https://antigravity.google/docs/skills/  
Subagents: https://antigravity.google/docs/subagents/

Use subagents for independent audits and parallel research. Do not delegate shared-file editing to multiple agents. The parent agent owns product decisions and merge integration. `/teamwork` or `/boost` may not be available on every plan; single-agent fallback is built into the master prompt.

## Browser automation

Antigravity's `/browser` subagent can operate a local Chrome browser through Chrome DevTools MCP when configured. It may capture screenshots/recordings. Verify setup and use synthetic accounts/data only: https://antigravity.google/docs/ide/browser?platform=linux

Playwright remains the repeatable automated test suite: https://playwright.dev/docs/best-practices

## Resume after context loss

Start a new session with:

> Resume MIND-DM from `docs/execution/PROJECT_STATE.md`. Read `WORK_LOG.md`, `HUMAN_APPROVAL_REGISTER.md`, `RELEASE_READINESS.md`, and the latest completion report. Verify repository status before doing anything. Continue the next eligible V2 prompt under the autonomous execution protocol. Do not repeat completed work or bypass any `BLOCKED-HUMAN` gate.
