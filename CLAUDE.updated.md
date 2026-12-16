# MEDSAFE-NG

AI-powered, offline-capable Medication Therapy Management (MTM) and pharmacovigilance platform for
Nigerian hospital and community pharmacies. TETFund NRF 2026 project (FUOYE coordinating, BMU
collaborating). 24 months, ₦60,000,000, 10 sites, about 40 pharmacists.

## Start here, every session

1. **`docs/CONTEXT-INDEX.md`** — which documents to load for the task in hand. Do not load all of
   `docs/`; load what the index lists.
2. **`docs/proposal/PROPOSAL-EXTRACT.md`** — every target, threshold and commitment, in markdown.
   Use this, not the `.docx`.
3. **`docs/ROADMAP.md`** — build stages 0–8 with exit criteria. Work stage by stage.
4. **`docs/engineering/claude-code-playbook.md`** — the prompts to run, in order, with the check that
   says each is done.

## Rules for working in this repository

- **Do not change a target.** Numbers in `docs/proposal/PROPOSAL-EXTRACT.md` and
  `ml/evaluation/thresholds.yaml` are commitments to the funder. If one looks unreachable, say so and
  use the documented fallback (usually `rules_only`); never quietly lower it.
- **Do not contradict an ADR** (`docs/adr/`). Write a new ADR to supersede one; never edit an accepted ADR.
- **One contract.** Data shapes live only in `packages/shared-schema`. Run `make codegen`; never
  hand-copy a type between apps, and never edit a generated file.
- **Ask before adding a dependency** that is not already in the stack below.
- **Say what you did not do.** An honest gap is more useful than a confident summary that omits it.

## Non-negotiables

- **Offline first.** Every clinical workflow except the clinical assistant (Engine 4) and the analytics
  dashboard works with no network. Measured: sync pass rate ≥ 99%.
- **Pharmacist in the loop.** No AI output writes to a clinical record without an accept / edit / reject
  decision, and that decision is stored. No default, no auto-accept, no accept-all.
- **Append-only clinical history.** DTPs, notes, decisions, ADR reports and annotations are never
  overwritten or deleted. Corrections supersede.
- **Privacy by design (NDPA 2023).** Pseudonymous patients; direct identifiers in one restricted,
  encrypted table; `apps/ai` never receives an identifier; append-only audit log of every identifiable
  read and every write.
- **Modules, not a monolith.** Same module name in every app; registered in `registry.ts` and
  `modules.php`; behind a per-site feature flag; **never importing from another module** — use the event bus.
- **Fail closed.** Missing input means no finding plus a recorded gap. Never a guessed value, and never
  silence presented as "no problem found".
- **Never commit** real patient data, credentials, `.env`, trained model binaries, MedDRA data, or
  anything under `ml/data/`.
- Clinical content changes in `packages/knowledge-base` need a named clinical pharmacist's sign-off,
  recorded in its `CHANGELOG.md`.
- Conventional commits with FR IDs (`feat(dtp): record cause and severity (FR-DTP-001)`); branches
  `feature/<stage>-<name>`.

## Three fields that are never defaulted

Getting these wrong silently destroys the trial analysis, and the damage is not recoverable afterwards:

| Field | Why |
|---|---|
| `drug_therapy_problems.source` | `pharmacist` vs `ai_accepted`/`ai_edited` **is** the effectiveness result |
| `ai_suggestions.shown_to_user` | Makes silent-mode comparison and alert burden measurable |
| `medication_reviews.is_training_mode` | Site training uses dummy patients; one forgotten exclusion contaminates the primary outcome |

And one that is derived, never stored: **trial phase**, from `sites.intervention_start_date` and the
record's `recorded_at` — never from sync time.

## Stack (fixed by the proposal; do not swap)

- `apps/web` — React + TypeScript PWA (Vite), Dexie/IndexedDB, Workbox, TanStack Query, React Router,
  Zod, `onnxruntime-web`, Vitest + Playwright
- `apps/api` — Laravel REST API under `/api/v1`, MySQL 8 (system of record, sync, auth, RBAC, audit)
- `apps/ai` — Python FastAPI (Engines 1–4, model registry; receives pseudonymised data only)
- `packages/shared-schema` — JSON Schema → generated TS / PHP / Python types (`scripts/codegen.sh`)
- `packages/knowledge-base` — versioned clinical content (drugs, classes, interactions, rules, mappings)
- `ml/`, `research/`, `infra/` (Docker Compose, CI), `docs/`

## Commands

- `./scripts/bootstrap.sh` — creates the Laravel, React and FastAPI apps (Stage 0). Needs PHP + Composer,
  Node + npm, Python.
- `make up` / `make down` — Docker Compose (`infra/docker/docker-compose.yml`)
- `make codegen` — regenerate types from the shared schemas
- `make test`, `make lint`

## The seven clinical modules (plus one research module)

| Module | Stage | Offline | Engine |
|---|---|---|---|
| `cmr` — medication review | 2 | yes | regimen auto-structuring |
| `dtp` — drug therapy problems | 2 / 3 / 6 | yes | **Engine 1** (on-device, SHAP) |
| `interactions` — interaction checker | 3 / 6 | yes | **Engine 2** (on-device ranking) |
| `pharmacovigilance` — e-Yellow Form | 4 / 6 | yes | **Engine 3** (server: MedDRA, Naranjo, PRR/ROR) |
| `messaging` — action plan and follow-up | 5 | yes | follow-up prioritisation |
| `analytics` — dashboards and KPIs | 5 | **no** | drift monitoring |
| `assistant` — clinical assistant | 6 | **no** | **Engine 4** (RAG, curated corpus only) |
| `annotation` — dual DTP annotation | 1 | yes | — (research only, lazy-loaded) |

## Current status

Scaffold plus a full specification set. The three apps have **not** been bootstrapped.

Already in place: ADRs 0001–0006 · six shared schemas · architecture, module, AI, clinical, research and
engineering specifications · requirements with FR/NFR IDs and a traceability table ·
`ml/evaluation/thresholds.yaml` · the PharmRef knowledge-base seed (931 drugs, 13 fields, 57 categories,
plus 3,836 unreviewed interaction candidates).

**Next step: Stage 0 — Foundations.** Begin with
`docs/engineering/claude-code-playbook.md` prompt 0.1.

Note on build order: **Stage 1 (research data tools) comes before Stage 2 (the clinical platform).**
Phase 1 of the study needs the eCRF and annotation tool by month 7, and the data model they establish
becomes the core of the platform.

## PharmRef

PharmRef is the team's own validated drug reference (931 medications, S-CVI/Ave 0.979, SUS 74.04) and is
the knowledge-base seed. It is a **single-file static HTML application**, held locally at
`~/pharmref/index.html` and under git with a remote — nothing needs recovering. Its typo-tolerant search
ranking should be ported to TypeScript for the medication picker. Details, including the
class-resolution problem in its interaction text, are in `docs/PHARMREF-RECOVERY.md`.

## Environment notes

- Developer machine is Windows 11. `*.sh` and `Makefile` need Git Bash or WSL2. See
  `docs/engineering/environment-setup.md` for the Windows traps worth knowing in advance.
- Timezone: Africa/Lagos. Store UTC, display local.
- The reference test device is a mid-range Android tablet. Performance targets are measured on it, not
  on a laptop.
- Model training happens on the budgeted GPU workstation only — identifiable data never leaves
  institutional control.
