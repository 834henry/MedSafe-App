# Context index — which document to load for which job

Claude Code should not load the whole `docs/` tree. Load `CLAUDE.md`, then only the rows below that
match the task in hand. Every document is authoritative for its own subject; where two disagree,
the order of precedence is:

1. `docs/proposal/PROPOSAL-EXTRACT.md` (the grant commitment — cannot be changed by a developer)
2. `docs/adr/` (decisions already taken)
3. The specific spec document
4. Existing code

## By task

| If you are about to… | Load these |
|---|---|
| Start any stage | `docs/ROADMAP.md`, `docs/engineering/claude-code-playbook.md`, this index |
| Check a number, target or threshold | `docs/proposal/PROPOSAL-EXTRACT.md`, `ml/evaluation/thresholds.yaml` |
| Create or change a database table | `docs/architecture/data-model.md`, `docs/architecture/offline-sync-spec.md`, ADR-0002, ADR-0003 |
| Add or change an API endpoint | `docs/architecture/api-contract.md`, `docs/requirements/user-roles-and-permissions.md` |
| Build a web screen | `docs/architecture/frontend-spec.md`, the relevant `docs/modules/<id>.md` |
| Work on sync, outbox or conflicts | `docs/architecture/offline-sync-spec.md`, ADR-0003 |
| Touch anything AI | `docs/architecture/ai-framework-spec.md`, ADR-0005, then `docs/ai/engine-N-*.md` |
| Build the rule engine | `docs/clinical/rules-catalogue.md`, `docs/clinical/dtp-taxonomy-and-causes.md` |
| Record or classify a DTP | `docs/clinical/dtp-taxonomy-and-causes.md`, `docs/modules/dtp.md` |
| Work on the e-Yellow Form | `docs/clinical/yellow-form-fields.md`, `docs/modules/pharmacovigilance.md` |
| Import or query drug data | `docs/architecture/knowledge-base-spec.md`, `docs/PHARMREF-RECOVERY.md` |
| Build the annotation or eCRF tool | `docs/research/research-data-tools-spec.md`, `docs/ai/dataset-spec.md` |
| Configure sites for the trial | `docs/research/stepped-wedge-and-site-config.md` |
| Write tests | `docs/engineering/testing-strategy.md`, `docs/engineering/definition-of-done.md` |
| Add logging or a dashboard metric | `docs/engineering/kpi-instrumentation.md` |
| Set up a machine | `docs/engineering/environment-setup.md` |
| Use a clinical or project term you are unsure of | `docs/GLOSSARY.md` |
| Train or register a model | `docs/ai/dataset-spec.md`, `docs/model-cards/TEMPLATE.md`, `ml/evaluation/thresholds.yaml` |
| Prove a requirement is met | `docs/requirements/traceability.md` |

## Full document list

### Binding source
- `docs/proposal/PROPOSAL-EXTRACT.md` — every commitment, target and constraint taken from the grant proposal
- `docs/proposal/MEDSAFE-NG NRF2026 Full Proposal.docx` — the original. Do not parse it; use the extract.

### Requirements
- `docs/requirements/functional-requirements.md` — FR-### with acceptance criteria
- `docs/requirements/non-functional-requirements.md` — NFR-### (offline, performance, power, security, accessibility)
- `docs/requirements/user-roles-and-permissions.md` — role × module × action matrix
- `docs/requirements/traceability.md` — proposal item → requirement → stage → evidence

### Architecture
- `docs/architecture/overview.md` — the three-app split
- `docs/architecture/security.md` — roles and controls (NDPA 2023)
- `docs/architecture/data-model.md` — entities, fields, relationships
- `docs/architecture/api-contract.md` — `/api/v1` surface
- `docs/architecture/offline-sync-spec.md` — outbox, cursors, conflict rules
- `docs/architecture/ai-framework-spec.md` — suggestion/decision lifecycle, engine modes, incidents, drift
- `docs/architecture/frontend-spec.md` — PWA, module anatomy, on-device inference
- `docs/architecture/knowledge-base-spec.md` — versioned clinical content and delta updates

### Modules (one per clinical capability)
`docs/modules/`: `annotation.md`, `cmr.md`, `dtp.md`, `interactions.md`, `pharmacovigilance.md`,
`messaging.md`, `analytics.md`, `assistant.md`

### AI and ML
- `docs/ai/dataset-spec.md` — de-identification, annotation, splits, κ
- `docs/ai/engine-1-dtp-detection.md`
- `docs/ai/engine-2-interaction-prioritisation.md`
- `docs/ai/engine-3-pharmacovigilance.md`
- `docs/ai/engine-4-clinical-assistant.md`
- `docs/model-cards/TEMPLATE.md`

### Clinical content
- `docs/clinical/dtp-taxonomy-and-causes.md` — the 7 categories, PCNE causes, label definitions
- `docs/clinical/rules-catalogue.md` — R-### deterministic rules
- `docs/clinical/yellow-form-fields.md` — NAFDAC field set, Naranjo, MedDRA

### Research
- `docs/research/research-data-tools-spec.md` — eCRF and dual annotation
- `docs/research/stepped-wedge-and-site-config.md` — trial mechanics in software

### Engineering
- `docs/engineering/claude-code-playbook.md` — **the prompts to run, stage by stage**
- `docs/engineering/definition-of-done.md`
- `docs/engineering/testing-strategy.md`
- `docs/engineering/kpi-instrumentation.md`
- `docs/engineering/environment-setup.md`

### Provenance
- `docs/PHARMREF-RECOVERY.md` — what was recovered from PharmRef, how, and what it may be used for
