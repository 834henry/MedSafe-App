# MEDSAFE-NG

AI-powered, offline-capable **Medication Therapy Management (MTM) and pharmacovigilance platform**
for Nigerian hospital and community pharmacies.

TETFund NRF 2026 project — FUOYE (coordinating) and Bayelsa Medical University (collaborating).

## What the platform does

| Module | Purpose | AI engine |
|---|---|---|
| Comprehensive medication review (CMR) | Pharmacotherapy Workup, personal medication record, reconciliation | Regimen auto-structuring (ATC mapping, dose normalisation) |
| DTP detection and documentation | Record drug therapy problems in 7 categories with cause, intervention, outcome | **Engine 1** — rules + gradient-boosted classifier, SHAP explanations, on-device (ONNX) |
| Interaction checker | Drug–drug and drug–food interactions | **Engine 2** — context-aware ranking by severity and patient risk |
| Pharmacovigilance (e-Yellow Form) | Electronic NAFDAC Yellow Form, offline queue, export to NPC | **Engine 3** — auto-fill, MedDRA coding, Naranjo prompts, PRR/ROR signals |
| Clinical assistant | Medicine-information questions | **Engine 4** — retrieval-augmented, curated national references only, online only |
| Action plan and communication | Prescriber–pharmacist messaging, referral, follow-up | Prioritised follow-up list |
| Analytics dashboard | Site and state indicators | Model performance and drift monitoring |

**Every AI output is advisory.** The pharmacist accepts, edits or rejects each suggestion, and
that decision is stored and fed back to improve the models.

## Repository layout

```
medsafe-ng/
├── apps/
│   ├── web/              React + TypeScript PWA (offline-first; on-device AI via ONNX Runtime Web)
│   ├── api/              Laravel REST API + MySQL (system of record, sync, auth, audit)
│   └── ai/               Python FastAPI AI service (training pipelines + server-side inference)
├── packages/
│   ├── shared-schema/    Single source of truth for data contracts (JSON Schema → TS / PHP / Python)
│   └── knowledge-base/   Versioned clinical content: drugs (PharmRef seed), interactions, EML, ATC
├── ml/                   Datasets (never committed), pipelines, evaluation, model registry, model cards
├── research/             Study instruments, protocols and statistical analysis code (R)
├── docs/                 Architecture, decisions (ADRs), requirements, governance, manuals
├── infra/                Docker, reverse proxy, CI/CD, deployment
└── scripts/              Developer tooling (bootstrap, codegen, seeding)
```

## Getting started

```bash
./scripts/bootstrap.sh      # creates the Laravel, React and FastAPI apps inside apps/
docker compose -f infra/docker/docker-compose.yml up
```

Read these first:
1. [`docs/ROADMAP.md`](docs/ROADMAP.md) — the build stages, in order, with exit criteria
2. [`docs/architecture/overview.md`](docs/architecture/overview.md) — how the pieces fit
3. [`docs/adr/`](docs/adr/) — the decisions already taken, and why

## Principles

1. **Offline first.** Every clinical workflow except the clinical assistant must work with no network.
2. **Pharmacist in the loop.** No AI output changes a record without a human decision.
3. **One contract, many languages.** Data shapes live in `packages/shared-schema`, never hand-copied.
4. **Modules, not a monolith.** Each clinical module is self-contained in every app, so features can be added or switched off per site.
5. **Privacy by design.** NDPA 2023: pseudonymous patients, encryption, least-privilege roles, full audit trail.
6. **Research-grade logging.** The platform is also the data-collection instrument for the stepped-wedge evaluation.
