# MEDSAFE-NG

AI-powered, offline-capable Medication Therapy Management (MTM) and pharmacovigilance platform
for Nigerian hospital and community pharmacies. TETFund NRF 2026 project (FUOYE coordinating, BMU collaborating).

The full grant proposal is in `docs/proposal/MEDSAFE-NG NRF2026 Full Proposal.docx`. It is the source of truth
for scope, KPIs and activities (A1–A16). `docs/ROADMAP.md` maps those onto build stages.

## Read before building
1. `docs/ROADMAP.md`: build stages 0–8, in order, with exit criteria. Work stage by stage.
2. `docs/architecture/overview.md` and `docs/architecture/security.md`
3. `docs/adr/`: decisions already taken. Don't contradict an ADR; write a new one to change it.
4. `CONTRIBUTING.md`: module layout, branches, commits, contract changes.

## Stack (fixed by the proposal; don't swap)
- `apps/web`: React + TypeScript PWA (Vite), Dexie/IndexedDB, Workbox, TanStack Query, React Router, Zod, onnxruntime-web, Vitest + Playwright
- `apps/api`: Laravel REST API under `/api/v1`, MySQL 8 (system of record, sync, auth, RBAC, audit)
- `apps/ai`: Python FastAPI (engines 1–4, model registry; receives pseudonymised data only)
- `packages/shared-schema`: JSON Schema contracts → generated TS / PHP / Python types (`scripts/codegen.sh`)
- `packages/knowledge-base`: versioned clinical content (drugs, interactions, rules, mappings)
- `ml/`, `research/`, `infra/` (Docker Compose, CI), `docs/`

## Commands
- `./scripts/bootstrap.sh`: creates the Laravel, React and FastAPI apps (Stage 0). Needs PHP + Composer, Node + npm, Python.
- `make up` / `make down`: Docker Compose (`infra/docker/docker-compose.yml`)
- `make codegen`: regenerate types from shared schemas
- `make test`, `make lint`

## Current status
Scaffold only: docs, schemas, ADRs, and a few stub files (`apps/web/src/modules/registry.ts`,
`apps/api/config/modules.php`, `apps/ai/app/engines/base.py`). The apps have not been bootstrapped yet.
Next step: **Stage 0 — Foundations**.

## Non-negotiable rules
- **Offline first.** Every clinical workflow except the clinical assistant (Engine 4) works with no network.
- **Pharmacist in the loop.** No AI output changes a record without an accept/edit/reject decision, which is stored.
- **One contract.** Data shapes live only in `packages/shared-schema`; never hand-copy types between apps.
- **Modules.** Each clinical module has the same name in every app, is registered in `registry.ts` and `modules.php`, and has a feature flag.
- **Privacy (NDPA 2023).** Pseudonymous patients, encryption, least-privilege roles, append-only audit log.
- **Never commit** real patient data, credentials, `.env`, or trained model files.
- Clinical content changes in `packages/knowledge-base` need clinical pharmacist sign-off, recorded in its `CHANGELOG.md`.
- Conventional commits (`feat(dtp): ...`); branches `feature/<stage>-<name>`.

## Environment notes
- Developer machine is Windows 11. Shell scripts (`*.sh`, `Makefile`) need Git Bash or WSL.
- Timezone: Africa/Lagos.
