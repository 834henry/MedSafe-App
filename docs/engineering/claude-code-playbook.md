# Claude Code playbook

The prompts to run, in order, with the context each one needs and the check that says it is done.

## How to use this

1. Work **one prompt at a time**. Each ends with something runnable.
2. Start each session by telling Claude Code which documents to read. It should not load all of
   `docs/`; `docs/CONTEXT-INDEX.md` says what matters for which job.
3. After each prompt, run the stated check yourself. Do not accept "done" without it.
4. Commit per prompt, with the FR IDs in the message: `feat(dtp): record DTP with cause and severity (FR-DTP-001, FR-DTP-002)`.
5. If a prompt produces too much at once to review, split it. A change you have not read is a change
   nobody has reviewed.

### The preamble worth repeating

Paste this at the start of a session, or keep it in `CLAUDE.md` (it is):

> Read `CLAUDE.md` and `docs/CONTEXT-INDEX.md` first, then only the documents the index lists for this
> task. Do not contradict an ADR — write a new one instead. Do not change a target in
> `docs/proposal/PROPOSAL-EXTRACT.md` or `ml/evaluation/thresholds.yaml`. Data shapes come from
> `packages/shared-schema` via `make codegen`; never hand-copy a type. Ask before adding a dependency
> that is not already in the stack. Tell me what you did **not** do.

That last sentence is worth more than it looks. The failure mode in a project this size is a confident
summary that omits the part that was skipped.

---

## Stage 0 — Foundations

### 0.1 Bootstrap the three apps

> Read `CLAUDE.md`, `docs/ROADMAP.md` Stage 0, and `docs/architecture/overview.md`.
> Run `./scripts/bootstrap.sh` and make it work on Windows 11 with Git Bash — report what it needs that
> is missing rather than guessing. Create the Laravel API in `apps/api`, the React + TypeScript Vite PWA
> in `apps/web`, and the FastAPI service in `apps/ai`, keeping the directory layout in
> `docs/architecture/frontend-spec.md`. Do not add any dependency beyond the stack listed in `CLAUDE.md`
> without telling me first.

**Check:** `docker compose -f infra/docker/docker-compose.yml up` starts API, web, MySQL and the AI
service; each responds to a health check.

### 0.2 Code generation from shared schemas

> Read ADR-0002 and `packages/shared-schema/README.md`. Implement `scripts/codegen.sh` so the six existing
> schemas generate TypeScript types and Zod schemas into `apps/web/src/generated/`, Pydantic models into
> `apps/ai/app/generated/`, and Laravel validation rules into `apps/api/app/Generated/`. Add `make codegen`.
> Add a CI check that fails if generated files are stale or hand-edited.

**Check:** change a field in `drug-therapy-problem.json`, run `make codegen`, and see all three apps' types
change. CI fails if you edit a generated file by hand.

### 0.3 Auth, sites, roles, audit

> Read `docs/architecture/security.md`, `docs/requirements/user-roles-and-permissions.md`,
> `docs/architecture/data-model.md` §1, and `docs/architecture/api-contract.md` (auth section).
> Implement users, sites, roles scoped per site, the eight roles, login with lockout, `/me`, `/bootstrap`,
> and the append-only `audit_log`. Use Laravel policies driven by `role_user` with the site in scope —
> one place, not per controller. Write a test for every row of the permission matrix: one allowed case and
> one denied case, with the denied case asserted at the API, not the UI.

**Check:** a user with `pharmacist` at site A gets 404 for a site-B patient by direct ID. Every login and
every identifier read writes an audit row.

### 0.4 Feature flags and module registry

> Read ADR-0004, `apps/web/src/modules/registry.ts`, `apps/api/config/modules.php`, and
> `docs/modules/README.md`. Implement per-site feature flags with the resolution order in
> `docs/architecture/ai-framework-spec.md` (site → global → code default `off`), the module registry on
> both sides, and the event bus with the event names in `docs/modules/README.md`. Add a CI check that
> fails when one module imports from another.

**Check:** with `module.dtp` off, the nav entry is absent **and** the routes 404. The cross-module import
check fails when you deliberately add one.

**Stage 0 exits when:** `docker compose up` shows a login page, CI is green, and a schema change
regenerates types in all three apps.

---

## Stage 1 — Research data tools (build before the clinical platform)

### 1.1 eCRF

> Read `docs/research/research-data-tools-spec.md` §1, `docs/architecture/data-model.md` §7,
> and `docs/ai/dataset-spec.md` (de-identification). Build the `audit_profiles` eCRF: abstraction form,
> ICD-10 coding, medication entry, server-side date shifting, and identifier screening on free text.
> The schema must make storing an identifier impossible — no name, address or hospital-number field
> exists. Validate server-side, and write a test that tries to store an identifier and fails.

**Check:** a profile can be abstracted with no network; there is no field or API path that accepts a name.

### 1.2 Annotation and blinding

> Read `docs/modules/annotation.md` and `docs/clinical/dtp-taxonomy-and-causes.md`. Build the annotation
> module: assignment of two annotators per profile, the annotation form with the seven categories, PCNE
> causes, severity, rationale and confidence, and an explicit "no DTP found". Enforce blinding **in the
> query layer** — a request by annotator A must never return B's annotation for the same profile. Write a
> test that calls the API directly with a crafted ID to prove it.

**Check:** the blinding test passes at the API level, not just in the UI.

### 1.3 Adjudication and κ

> Read `docs/research/research-data-tools-spec.md` §3. Build the adjudication screen and the automatic
> agreement report: Cohen's κ per category with 95% CIs, plus observed and expected agreement, and
> whether each category meets 0.70. Use `ml/evaluation/thresholds.yaml` for the threshold — do not
> hard-code 0.70.

**Check:** seed 100 annotated profiles with known agreement and verify κ against a hand calculation.
Do not trust the implementation without checking one number by hand.

### 1.4 Splits and dataset card

> Read `docs/ai/dataset-spec.md`. Implement the site-stratified 70/15/15 split, derived from a hash of
> the stable patient ID with a fixed salt so it is idempotent. Exclude the two Ekiti external-validation
> sites entirely. Generate the dataset card with per-category positive counts per split. Add a CI test
> asserting the patient-ID intersection across splits is empty.

**Check:** running the split twice gives identical assignments; the leakage test passes; the card reports
per-category positives.

**Stage 1 exits when:** the 100-profile calibration round is completed in the tool and the κ report is
generated automatically.

---

## Stage 2 — Core clinical platform, no AI

### 2.1 Offline foundation first

> Read `docs/architecture/offline-sync-spec.md` and ADR-0003. Implement the Dexie stores, the outbox, the
> `POST /sync` endpoint with per-operation idempotency by `op_id`, cursor paging, and the conflict rules
> (append-only clinical records; last-writer-wins on mutable fields with the loser kept and flagged).
> Then write the ten Playwright scenarios listed at the end of that document, and report the measured
> pass rate in CI output.

Build this **before** any clinical screen. Retrofitting offline onto screens that assume a network is a
rewrite, and the ≥ 99% sync KPI is a Stage 2 exit criterion.

**Check:** all ten scenarios pass; CI prints the pass rate; replaying a batch creates no duplicates.

### 2.2 Patients and medications

> Read `docs/modules/cmr.md`, `docs/architecture/data-model.md` §2, and FR-PAT-001…010. Build pseudonymous
> patients with site study codes, the restricted and audited identifier endpoint, conditions with ICD-10,
> allergies, and the medication editor with normalisation (`frequency_per_day`, `daily_dose_mg`) and
> Cockcroft–Gault creatinine clearance shown with its inputs. Put every unit conversion in one shared
> utility in `core/`, with unit tests.

**Check:** no identifier appears in the patient list, any export, or any AI payload. Normalisation
populates both derived fields and reports what it could not resolve.

### 2.3 Review and manual DTPs

> Read `docs/modules/cmr.md` and `docs/modules/dtp.md`. Build the review following the Pharmacotherapy
> Workup as four explicit steps, with completion blocked while any step is unticked, `duration_seconds`
> recorded, drafts checkpointed on blur and `visibilitychange`, and manual DTP recording across all seven
> categories with cause, severity, intervention and outcome. Implement superseding; make delete and
> clinical update impossible. `source` is set explicitly by the creating code path — never defaulted.

**Check:** complete a full review on a tablet in airplane mode and confirm it syncs correctly on
reconnection. That is the Stage 2 exit criterion; actually do it on a tablet.

---

## Stage 3 — Knowledge base and rules

### 3.1 Import PharmRef

> Read `docs/architecture/knowledge-base-spec.md` and `docs/PHARMREF-RECOVERY.md`. Write
> `scripts/extract_pharmref.py` (the algorithm is described in the recovery document) and the importer
> for `packages/knowledge-base/drugs/pharmref-drugs-v1.json` into `kb_drugs`, with `kb_versions`,
> checksums, `/kb/bundle`, `/kb/delta`, and the device snapshot under 15 MB.

**Check:** 931 drugs with all 13 fields, searchable offline; a version bump transfers only deltas.

### 3.2 Drug classes — do this before interactions

> Read `docs/architecture/knowledge-base-spec.md` (classes and the candidate-resolution procedure).
> Implement `kb_drug_classes` and `kb_drug_class_members` with the class codes listed there, and the
> class-aware interaction lookup that expands a patient's medicines to `{drug ids} ∪ {class ids}` and
> matches symmetrically. Produce a worklist of the 2,981 unresolved candidate terms grouped by frequency,
> for clinical review.

Only 855 of 3,836 candidate pairs name a drug; the rest name a class. A flat pair table discards three
quarters of the content, so the class layer is not an enhancement.

**Check:** a class-level rule (for example an NSAID with an anticoagulant) fires for a drug that is a
member of the class but is not named in the rule.

### 3.3 Interaction checker

> Read `docs/modules/interactions.md` and FR-INT-001…008. Build detection against reviewed knowledge-base
> content only — a null or unreviewed severity must fail import and never reach a user. Record every alert
> generated with `was_shown`, and the action taken from the closed list. Drug–food and drug–herbal
> interactions surface as counselling, separately.

**Check:** 15 medicines checked in under 200 ms offline; an unreviewed row cannot produce an alert;
alert burden per review is computable.

### 3.4 Rule engine with coverage

> Read `docs/clinical/rules-catalogue.md`. Implement the rules as pure functions returning `Finding[]`,
> registered in `kb_rules`, each with a positive, a negative and a missing-data test. Implement the
> **coverage report** alongside findings — medicines with no dose rule, no renal rule or no ATC mapping,
> and missing patient inputs — and show it in the findings panel. Implement `rules_only` mode per DTP
> category now, before any model exists.

Coverage is not optional. "No problems found" where most of the regimen had no dose rule is misleading,
and a pharmacist misled once will not trust the platform again.

**Check:** every rule has its three tests; the findings panel shows coverage; a category can be switched
to `rules_only` and the UI names the rule instead of a confidence.

---

## Stage 4 — e-Yellow Form

> Read `docs/clinical/yellow-form-fields.md` and `docs/modules/pharmacovigilance.md`. Build the form
> **rendered from the schema**, offline-capable, with live completeness scoring weighted to the WHO
> minimum criteria, the queue that survives restart, immutability after `queued`, follow-up reports with
> `parent_report_id`, the NPC export as a swappable adapter, and acknowledgement recording. Subscribe to
> `DtpRecorded{category: 5}` to offer a pre-filled report — and make it work with the `dtp` module's flag
> off. `reaction_text` is the reporter's words and must never be overwritten.

**Check:** complete and queue a report entirely offline, restart the device, and confirm it submits
intact; a submitted report cannot be edited.

---

## Stage 5 — Communication, follow-up, analytics

### 5.1 Messaging and follow-up

> Read `docs/modules/messaging.md`. Build threads scoped to patient, review or DTP, the five message
> types, the prescriber accept/decline that updates `prescriber_response`, referrals, and the follow-up
> list sorted by an explainable `priority_score` with the reason shown beside each item.

### 5.2 Analytics and KPIs

> Read `docs/modules/analytics.md` and `docs/engineering/kpi-instrumentation.md`. Build the site and
> state dashboards, the AI monitoring views, the A1–A16 KPI scorecard with red/amber/green, and the
> de-identified research exports shaped for the analysis plan in
> `docs/research/stepped-wedge-and-site-config.md`. Exclude `is_training_mode` in a single shared query
> scope and test it. Split DTP counts by `source` and by trial phase derived from dates.

**Check:** dashboard figures match a hand computation on a seeded dataset. Insert a training-mode row and
assert it is absent from every metric. Verify phase attribution with records either side of a switch-over
date, including one created before and synced after.

---

## Stage 6 — AI framework, then engines

### 6.1 The framework, before any model

> Read `docs/architecture/ai-framework-spec.md` and ADR-0005. Implement `ai_suggestions` and
> `pharmacist_decisions` (written in `silent` mode too), mode resolution per site / engine / DTP category
> defaulting to `off`, the engine kill switch effective within minutes, the shared AI suggestion
> component (accept / edit / reject, no default, no auto-accept, no accept-all, undecided stays
> undecided), the closed reject-reason list, `ai_incidents` with the 72-hour clock, the model registry
> with its promotion gates enforced in code **and** the database, and the drift pipeline against a stub
> model. Write a test that feeds a payload containing a name and asserts the stored `input_snapshot` does
> not contain it.

Do all of this before training anything. Steps 1–7 of §"Build order inside Stage 6" in the framework spec
are the proposal's SO4 commitments; a model built first means rebuilding the clinical modules.

**Check:** a suggestion with `shown_to_user = true` and no decision writes no clinical record; a model
with `passed_thresholds = false` cannot be set active, at the API and at the database.

### 6.2 Engine 1

> Read `docs/ai/engine-1-dtp-detection.md` and `docs/ai/dataset-spec.md`. Build the feature pipeline in
> `apps/ai`, used identically at training and inference. Train in the documented order: rules-only
> baseline, logistic regression, gradient boosting, hybrid — and report all four per category. Evaluate on
> the held-out test set with AUROC, AUPRC, sensitivity, specificity, PPV, NPV, F1, calibration slope and
> intercept, bootstrap CIs, and the fairness strata. Choose the operating point on validation and freeze
> it before touching the test set. Export to ONNX and add a CI check that Python and ONNX predictions
> match across the whole test set. Write the model card from `docs/model-cards/TEMPLATE.md`.

**Check:** per-category positive counts reported before any metric; thresholds come from
`ml/evaluation/thresholds.yaml`; a category below threshold is set to `rules_only` rather than shipped.

### 6.3 Engines 2, 3, 4

> Engine 2: read `docs/ai/engine-2-interaction-prioritisation.md`. Ship the transparent scoring function
> first; the learned ranker only once action data exists. Ranking must never suppress a major or
> contraindicated alert — test that.
>
> Engine 3: read `docs/ai/engine-3-pharmacovigilance.md`. Build auto-fill, then MedDRA candidate coding
> (lexical first), then Naranjo pre-answers, then PRR/ROR with a minimum case count. Confirm the MedDRA
> licence is in place before release; never commit MedDRA data.
>
> Engine 4: read `docs/ai/engine-4-clinical-assistant.md`. Build the closed-corpus retrieval pipeline
> with the scope check, the relevance floor that refuses rather than answers, citation verification, and
> the 200-question harness in the repository. The engine stays `off` until it scores ≥ 90% with zero
> critical errors.

---

## Stage 7 — Hardening

> Read `docs/requirements/non-functional-requirements.md` and `docs/engineering/testing-strategy.md`.
> Measure every NFR-PRF target against a throttled profile in CI and report the numbers. Implement
> session timeout with device PIN, remote wipe, and dependency scanning. Prepare the silent-mode run:
> four weeks with every engine `silent`, and the comparison report against pharmacists' independent
> judgements. Produce the fairness report across setting, locality, sex and age band. Support the
> penetration test and the DPIA.

**Check:** the performance numbers are measured, not asserted; SUS ≥ 70 and task completion ≥ 85% at
usability round 2; zero critical vulnerabilities before rollout.

---

## Stage 8 — Rollout

> Read `docs/research/stepped-wedge-and-site-config.md`. Implement site trial-phase configuration with
> auditing, the training mode with dummy patients, the control-period documentation-audit path with
> `collection_method`, live rollout monitoring including days since last sync per device, and the external
> validation pipeline for the Ekiti sites.

**Check:** phase attribution is correct across switch-over boundaries; training rows are excluded
everywhere; a site that stops syncing raises an alert.

---

## Prompts worth running repeatedly

**Before a release**

> Check this branch against `docs/engineering/definition-of-done.md`. For each item, say whether it is
> met, with evidence. List what is not met and what is untested. Do not fix anything yet.

**When a target looks unreachable**

> This looks like it will miss [target] in `docs/proposal/PROPOSAL-EXTRACT.md`. Do not change the target.
> Set out the options, including the documented fallback, and what each costs. Write it up as a draft ADR.

**After a stage**

> Update `docs/requirements/traceability.md` for everything completed in this stage, with the evidence
> for each row. List proposal commitments with no corresponding test.

**When something feels over-built**

> Read `docs/ROADMAP.md`. Tell me what in this branch belongs to a later stage, and what in the current
> stage is still missing. Recommend what to cut.
