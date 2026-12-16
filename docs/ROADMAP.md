# Build roadmap

The build is split into **stages**. Each stage ends with something that works and can be shown to users.
Stages map onto the proposal's activities (A1–A16) and KPIs so progress reports write themselves.

| Stage | Name | Proposal link | Months (proposal) | Depends on |
|---|---|---|---|---|
| 0 | Foundations | A7 (setup) | now | — |
| 1 | Research data tools: audit eCRF and DTP annotation | A2, A4 (SO2: ≥3,000 profiles, κ ≥ 0.70) | 1–7 | 0 |
| 2 | Core clinical platform (no AI) | A7 | 6–10 | 0, 1 |
| 3 | Knowledge base and rule engine | A7 | 8–11 | 2 |
| 4 | Pharmacovigilance: e-Yellow Form | A7, A6 (fields agreed with NPC) | 9–12 | 2 |
| 5 | Communication, follow-up and analytics | A7 | 10–13 | 2 |
| 6 | AI framework and engines 1–4 | A8 (AUROC ≥ 0.80; assistant ≥ 90%) | 9–14 | 1, 3, 4 |
| 7 | Hardening: usability, silent mode, security | A9, A10 (SUS ≥ 70; 0 critical vulns) | 13–16 | 6 |
| 8 | Rollout: stepped-wedge, monitoring, external validation | A11–A13 | 16–22 | 7 |

---

## Stage 0 — Foundations
**Goal:** a repo anyone on the team can clone and run in one command.
- Bootstrap Laravel, React (Vite + TS) and FastAPI apps; Docker Compose with MySQL.
- CI: lint + test on every pull request.
- Shared schemas wired to code generation (TS, PHP, Python).
- Auth skeleton: users, sites, roles (see `docs/architecture/security.md`).
- Feature-flag service (per site, per module, per AI engine).
- Append-only audit log.

**Exit:** `docker compose up` shows a login page; CI is green; a schema change regenerates types in all three apps.

## Stage 1 — Research data tools (build first: Phase 1 needs them)
**Goal:** the electronic case report form for the baseline audit and the dual-annotation tool that creates the AI training dataset.
- eCRF: abstract a medication profile; de-identify at source (study codes, date shifting); ATC mapping; ICD-10 coding; dose normalisation.
- Annotation: two independent annotators per profile, blinded to each other; 7 DTP categories + PCNE cause codes; adjudication screen for the senior pharmacist.
- Agreement report: Cohen's κ per category; calibration round of 100 profiles.
- Export: site-stratified 70/15/15 train/validation/test split, no patient in two sets.

**Exit:** 100-profile calibration round completed in the tool; κ report generated automatically.
**Why first:** the data model built here (patients, medications, DTPs) becomes the core of the clinical platform, and the dataset it produces is what Engine 1 is trained on.

## Stage 2 — Core clinical platform (no AI yet)
- Patient (pseudonymous) and medication profile; personal medication record.
- Comprehensive medication review following the Pharmacotherapy Workup (indication → effectiveness → safety → adherence).
- Manual DTP documentation: category, cause, intervention, outcome, prescriber acceptance.
- **Offline-first sync** (outbox, client IDs, conflict rules — ADR-0003). KPI: offline sync pass rate ≥ 99%.
- PWA install, service worker, IndexedDB.

**Exit:** a pharmacist completes a full review on a tablet in airplane mode and it syncs correctly when back online.

## Stage 3 — Knowledge base and rule engine
- Import PharmRef (931 medications) into `packages/knowledge-base` with versioning.
- Interaction data: PharmRef + ONC high-priority list, clinically reviewed.
- Rule engine for DTPs (dose ranges, renal adjustment, duplicates, untreated indications) — this is also the **rules-only fallback** required when a model misses its threshold.
- Interaction checker (rule-based severity, before AI ranking).
- Knowledge base ships to devices for offline use, with delta updates.

## Stage 4 — Pharmacovigilance: e-Yellow Form
- Electronic Yellow Form with the field set agreed with NAFDAC NPC (draft in `shared-schema`).
- Start a report straight from a DTP of type "adverse drug reaction" (pre-filled).
- Offline queue; export in the format NPC accepts (interim) → direct transmission later.
- Completeness checks before submission.

## Stage 5 — Communication, follow-up and analytics
- Secure prescriber–pharmacist messaging and referral; follow-up scheduler.
- Dashboard: reviews, DTPs, interventions accepted, ADR reports, per site and state.
- Research exports for the stepped-wedge analysis.

## Stage 6 — AI framework and engines
Build the **framework before any model** (ADR-0005):
- `ai_suggestion` record: engine, model version, inputs hash, output, confidence, explanation.
- `pharmacist_decision`: accept / edit / reject + reason → feedback dataset.
- Model registry, per-engine modes: `off`, `silent`, `active`, `rules_only` (per DTP category).
- AI incident log with 72-hour review.

Then the engines:
1. **DTP detection** — logistic regression baseline → gradient boosting; SHAP; export to ONNX; on-device inference. Accept: AUROC ≥ 0.80, sensitivity ≥ 0.80 at PPV ≥ 0.50.
2. **Interaction prioritisation** — risk-weighted ranking (age, renal function, number of medicines), learns from overrides.
3. **Pharmacovigilance AI** — reaction text → MedDRA (licence needed), Naranjo prompts, PRR/ROR signal dashboard.
4. **Clinical assistant** — RAG over EML, STGs and NAFDAC alerts; citations; refuses out-of-scope. Accept: ≥ 90% on 200 questions, zero critical errors.

Every engine gets a model card (`docs/model-cards/`).

## Stage 7 — Hardening
- Usability rounds 1 and 2 (SUS ≥ 70; task completion ≥ 85%).
- 4-week silent-mode run; compare AI with pharmacists' independent judgements.
- Fairness by setting, location, sex and age group.
- Penetration test; NDPA data-protection impact assessment; user manuals.

## Stage 8 — Rollout and evaluation support
- Site phase configuration for the stepped-wedge sequence (control → intervention date per site).
- Training mode with dummy patients.
- Live monitoring: usage, AI acceptance/override, drift.
- External validation pipeline for the Ekiti sites.

---

## Future features (designed for, not built now)
- Direct API submission to NAFDAC NPC / VigiBase-compatible ICSR (E2B R3).
- FHIR R4 interface to national digital-health systems (resource names already aligned — ADR-0006).
- NHIA reimbursement reporting of pharmacist cognitive services.
- Additional languages (Pidgin, Yoruba, Hausa, Igbo, Ijaw) for patient-facing materials.
- Multi-state / national tenancy.
