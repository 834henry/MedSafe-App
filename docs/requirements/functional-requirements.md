# Functional requirements

Numbered requirements with testable acceptance criteria. Every FR carries the build stage from
`docs/ROADMAP.md` and the proposal objective it serves. Module documents reference these IDs; use the
IDs in commit messages, tests and progress reports.

**Status of this document.** Activity A6 commits to a *signed-off requirements specification* produced
with end-users at two co-design workshops by M7. This document is the engineering baseline that goes
*into* those workshops. Requirements marked **[co-design]** are expected to change. Do not treat an
unmarked requirement as immutable either — record changes here, with a date and the workshop reference.

Priority uses MoSCoW, as the proposal specifies for the workshops: **M**ust, **S**hould, **C**ould, **W**on't-now.

---

## Platform and access (FR-PLT)

| ID | Requirement | Acceptance criteria | Pri | Stage | SO |
|---|---|---|---|---|---|
| FR-PLT-001 | A user signs in with email and password, and MFA where enrolled | Valid credentials return a token, roles per site and resolved feature flags; 5 failed attempts lock the account for a set period; every attempt is audited | M | 0 | — |
| FR-PLT-002 | A user holds roles scoped to one or more sites | A user with `pharmacist` at site A and nothing at site B can see no site-B data by any route, including direct ID access | M | 0 | — |
| FR-PLT-003 | Every module is behind a per-site feature flag | With the flag off, the nav entry is absent and the module's routes return 404 | M | 0 | — |
| FR-PLT-004 | The app works as an installable PWA | Installs on the reference Android tablet; cold start with no network reaches a usable patient list in under 3 s | M | 2 | SO3 |
| FR-PLT-005 | Session times out and resumes with a device PIN on shared tablets | After the timeout, clinical data is not visible until the PIN is entered | M | 2 | — |
| FR-PLT-006 | An administrator can remotely wipe a device's offline store | On next contact the device reports unsynced work, then clears IndexedDB | M | 7 | — |
| FR-PLT-007 | Every read of identifiable data and every write is audited | An `audit_log` row exists for each, with user, site, entity, time and request ID | M | 0 | — |
| FR-PLT-008 | A user can switch between sites they belong to | The active site is explicit on screen; new records take that site | S | 2 | — |
| FR-PLT-009 | The app refuses to run against an unsupported schema version | A stale client receives 410 and is prompted to update, losing no queued work | M | 0 | SO3 |

## Offline and synchronisation (FR-SYN)

| ID | Requirement | Acceptance criteria | Pri | Stage | SO |
|---|---|---|---|---|---|
| FR-SYN-001 | Every clinical workflow except the assistant completes with no network | Each `offline: true` module passes an end-to-end Playwright run with the network disabled | M | 2 | SO3 |
| FR-SYN-002 | Writes queue in a device outbox and survive restart and power loss | After a hard reload mid-review, the outbox is intact and the draft is resumable | M | 2 | SO3 |
| FR-SYN-003 | Sync is idempotent | The same batch delivered twice produces exactly one record per operation | M | 2 | SO3 |
| FR-SYN-004 | Sync is resumable | A connection dropped mid-pull resumes from the stored cursor with no gap and no repeat | M | 2 | SO3 |
| FR-SYN-005 | Clinical records are append-only; corrections supersede | No API path can delete or overwrite a DTP, note, decision or submitted ADR report | M | 2 | SO3 |
| FR-SYN-006 | Concurrent edits to mutable fields resolve last-writer-wins and keep the loser | The losing version is retrievable and flagged `needs_review` | M | 2 | SO3 |
| FR-SYN-007 | Sync status is always visible and truthful | Pending and needs-attention counts shown; "saved" is never presented as "synced" | M | 2 | SO3 |
| FR-SYN-008 | The measured sync pass rate is ≥ 99% | The fault-injection suite reports the rate in CI output | M | 2 | SO3 |

## Patients and medicines (FR-PAT)

| ID | Requirement | Acceptance criteria | Pri | Stage | SO |
|---|---|---|---|---|---|
| FR-PAT-001 | A pharmacist registers a patient under a site study code, with no direct identifiers in the clinical record | Patient list, exports and AI payloads contain no name or hospital number | M | 2 | SO3 |
| FR-PAT-002 | Direct identifiers are stored separately, encrypted, and reachable only through a restricted, audited endpoint | A `researcher` receives 403; every access writes an audit row | M | 2 | — |
| FR-PAT-003 | Conditions are recorded with ICD-10 codes | Searchable code picker; free text allowed with the code left null | M | 2 | SO3 |
| FR-PAT-004 | Allergies are recorded with substance and reaction | Feeds rule R-015 | M | 2 | SO3 |
| FR-PAT-005 | Medicines are entered from the knowledge base with typo-tolerant search | 931 drugs searchable offline; PharmRef ranking reproduced; unit-tested | M | 3 | SO3 |
| FR-PAT-006 | Entered regimens are normalised on save | `frequency_per_day` and `daily_dose_mg` are populated; conversions live in one shared utility | M | 3 | SO3 |
| FR-PAT-007 | Free-text medicines are allowed when not in the knowledge base | Stored with `kb_drug_id` null and reported as a formulary gap | M | 3 | SO3 |
| FR-PAT-008 | Creatinine clearance is calculated from recorded values | Cockcroft–Gault from age, sex, weight and creatinine; shown with its inputs; absent if any input is missing | M | 3 | SO3 |
| FR-PAT-009 | Herbal and OTC medicine use is captured | `is_herbal` / `is_otc` flags; feeds R-041 | M | 2 | SO3 |
| FR-PAT-010 | Medicines can be reconciled across settings | Two lists compared; differences presented for resolution; the resolution is recorded | S | 2 | SO3 |

## Comprehensive medication review (FR-CMR)

| ID | Requirement | Acceptance criteria | Pri | Stage | SO |
|---|---|---|---|---|---|
| FR-CMR-001 | A review follows the Pharmacotherapy Workup: indication → effectiveness → safety → adherence | The four steps are explicit; a review cannot be completed with a step unticked | M | 2 | SO3 |
| FR-CMR-002 | A review can be paused and resumed, including across a power loss | Draft state restores to the field last completed | M | 2 | SO3 |
| FR-CMR-003 | Review duration is recorded | `duration_seconds` populated; feeds the "time per review" outcome | M | 2 | SO5 |
| FR-CMR-004 | A personal medication record can be produced for the patient | Printable, plain-language, lists purpose and how to take each medicine | S | 2 | SO3 |
| FR-CMR-005 | A review in training mode uses dummy patients and is excluded from all analysis | `is_training_mode` rows absent from every KPI query, dashboard and export | M | 8 | SO5 |
| FR-CMR-006 | **[co-design]** The regimen is auto-structured on entry (ATC mapping, dose normalisation) | Suggested ATC code and normalised dose offered for confirmation, never silently applied | S | 3 | SO3 |

## DTP detection and documentation (FR-DTP)

| ID | Requirement | Acceptance criteria | Pri | Stage | SO |
|---|---|---|---|---|---|
| FR-DTP-001 | A pharmacist records a DTP in one of the seven categories with a PCNE cause, description and severity | All seven selectable; category and severity required | M | 2 | SO3 |
| FR-DTP-002 | A DTP records intervention, prescriber response and outcome | Closed lists per `docs/clinical/dtp-taxonomy-and-causes.md` | M | 2 | SO5 |
| FR-DTP-003 | `source` distinguishes pharmacist, rule, AI-accepted and AI-edited | Never defaulted; set by the code path that created the record | M | 2 | SO5 |
| FR-DTP-004 | A DTP is corrected by superseding, not editing | A superseding record references the original; both are retrievable | M | 2 | SO3 |
| FR-DTP-005 | The rule engine proposes findings with explanations | Each finding names the medicine, the number and the rule ID | M | 3 | SO3 |
| FR-DTP-006 | The rule engine reports coverage alongside findings | Medicines with no dose rule, no renal rule or no ATC mapping, and missing patient inputs, are listed | M | 3 | SO3 |
| FR-DTP-007 | Engine 1 proposes DTPs with SHAP explanations and confidence, on-device | Inference under 500 ms cold on the reference tablet; an `ai_suggestion` written every time | M | 6 | SO3 |
| FR-DTP-008 | Any DTP category can be switched to `rules_only` independently | Flag per category; the UI shows the rule identifier instead of a confidence | M | 3 | SO3 |
| FR-DTP-009 | Recording a category-5 DTP offers a pre-filled e-Yellow Form | Event-driven, so the form works with the DTP module's flag off | M | 4 | SO5 |
| FR-DTP-010 | Documented DTPs per pharmacist per month is queryable | Reported by site and period, excluding training mode, split by `source` | M | 5 | SO5 |

## Interaction checking (FR-INT)

| ID | Requirement | Acceptance criteria | Pri | Stage | SO |
|---|---|---|---|---|---|
| FR-INT-001 | Drug–drug interactions are detected locally for the active regimen | 15 medicines checked in under 200 ms offline | M | 3 | SO3 |
| FR-INT-002 | Interaction rules may name a drug **or a drug class** on either side | Class membership resolved at query time; the 2,981 class-level candidates are usable | M | 3 | SO3 |
| FR-INT-003 | Drug–food and drug–herbal interactions are detected | Separate table; surfaced as counselling | M | 3 | SO3 |
| FR-INT-004 | Only interactions with a clinically reviewed severity generate an alert | An unreviewed or null-severity row fails import and never reaches a user | M | 3 | SO3 |
| FR-INT-005 | Engine 2 ranks alerts by severity and patient risk | Ranking explains the factors that moved it; learns from overrides | M | 6 | SO3 |
| FR-INT-006 | Every alert generated is recorded, with whether it was shown | Enables alert burden per review and silent-mode comparison | M | 3 | SO5 |
| FR-INT-007 | The action taken on an alert is recorded | Closed list; this is the "interactions acted on" outcome | M | 3 | SO5 |
| FR-INT-008 | Alert burden per review is reported and watched for increase | Dashboard metric; a rise triggers review | M | 5 | SO5 |

## Pharmacovigilance (FR-PV)

| ID | Requirement | Acceptance criteria | Pri | Stage | SO |
|---|---|---|---|---|---|
| FR-PV-001 | **[co-design]** The e-Yellow Form captures the NPC-agreed field set | Form renders from the schema; adding a field needs no UI rewrite | M | 4 | SO5 |
| FR-PV-002 | A report can be started from an ADR-category DTP, pre-filled | Patient, suspect medicine, concomitant medicines and reaction text carried over | M | 4 | SO5 |
| FR-PV-003 | A report is completable and queueable offline | Survives restart; submits when connectivity returns | M | 4 | SO5 |
| FR-PV-004 | Completeness is scored live with missing fields named | WHO minimum criteria weighted; submission blocked if any is absent | M | 4 | SO5 |
| FR-PV-005 | A submitted report is immutable; corrections are follow-up reports | `parent_report_id` set; the original is unchanged | M | 4 | SO5 |
| FR-PV-006 | Reports export in the format NPC accepts | Swappable adapter; batch ID recorded | M | 4 | SO5 |
| FR-PV-007 | The NPC acknowledgement reference is recorded | This, not submission, is the KPI evidence | M | 4 | SO5 |
| FR-PV-008 | Engine 3 suggests MedDRA codes for reaction text | Candidates with scores and the matched text span; the reporter's own words are never overwritten | S | 6 | SO3 |
| FR-PV-009 | Engine 3 pre-answers Naranjo questions it can derive | Every answer confirmed by the pharmacist before scoring | S | 6 | SO3 |
| FR-PV-010 | A PRR/ROR signal dashboard is available to researchers and NPC liaison | Aggregate only; minimum case count before display; wording states signal ≠ causation | S | 6 | SO6 |

## Communication, follow-up, analytics (FR-COM, FR-ANA)

| ID | Requirement | Acceptance criteria | Pri | Stage | SO |
|---|---|---|---|---|---|
| FR-COM-001 | A pharmacist messages a prescriber about a patient, in a thread | Participants validated against site scope; append-only | M | 5 | SO5 |
| FR-COM-002 | An intervention proposal can be accepted or declined by a prescriber | Updates the DTP's `prescriber_response` | M | 5 | SO5 |
| FR-COM-003 | A referral can be raised and tracked | Status lifecycle; closable | S | 5 | SO3 |
| FR-COM-004 | Follow-ups are scheduled and prioritised | List sorted by `priority_score`; overdue items surfaced | M | 5 | SO3 |
| FR-COM-005 | Communication events are countable | Feeds the communication-events outcome | M | 5 | SO5 |
| FR-ANA-001 | A site dashboard shows reviews, DTPs, interventions accepted, ADR reports | Filterable by period; excludes training mode | M | 5 | SO5 |
| FR-ANA-002 | A state-level dashboard aggregates across sites | Role-gated | S | 5 | SO6 |
| FR-ANA-003 | AI acceptance, override and alert-burden metrics are shown | Per engine, per site, per DTP category | M | 6 | SO4 |
| FR-ANA-004 | A KPI scorecard reports the A1–A16 targets red/amber/green | Matches `docs/engineering/kpi-instrumentation.md`; exportable for quarterly M&E | M | 5 | — |
| FR-ANA-005 | De-identified research exports support the planned analyses | Site, period, pharmacist, phase and `source` present; identifiers absent; audited | M | 5 | SO5 |

## Clinical assistant (FR-AST)

| ID | Requirement | Acceptance criteria | Pri | Stage | SO |
|---|---|---|---|---|---|
| FR-AST-001 | The assistant answers medicine-information questions from curated national references only | Sources limited to EML, STGs, NAFDAC alerts and the knowledge base | M | 6 | SO3 |
| FR-AST-002 | Every answer carries citations to document and section | An answer without a citation is returned as a refusal | M | 6 | SO3 |
| FR-AST-003 | Out-of-scope questions are refused | Diagnosis, individual treatment decisions and non-medicine questions declined with a reason | M | 6 | SO3 |
| FR-AST-004 | The assistant is online-only and says so when unavailable | Never presents an empty result as an answer | M | 6 | SO3 |
| FR-AST-005 | The assistant scores ≥ 90% with zero critical errors on 200 graded questions before release | Two independent pharmacist graders; harness in the repository | M | 6 | SO3 |

## AI governance (FR-GOV)

| ID | Requirement | Acceptance criteria | Pri | Stage | SO |
|---|---|---|---|---|---|
| FR-GOV-001 | Every engine output is stored as an `ai_suggestion`, in every mode | Written in `silent` mode too, with `shown_to_user` false | M | 6 | SO4 |
| FR-GOV-002 | Every shown suggestion requires an accept / edit / reject decision | No clinical record is written without one; no default, no auto-accept, no accept-all | M | 6 | SO4 |
| FR-GOV-003 | Rejections use a closed reason list | Free-text-only rejection is not possible | M | 6 | SO4 |
| FR-GOV-004 | Engine mode is configurable per site, per engine, per DTP category | Default `off`; a missing flag never resolves to `active` | M | 6 | SO3 |
| FR-GOV-005 | An engine can be suspended at every site within minutes | One administrative action; devices honour it on next sync or resume | M | 6 | SO4 |
| FR-GOV-006 | Any user can raise an AI incident from the UI | Starts the ≤ 72-hour review clock; register exportable | M | 6 | SO4 |
| FR-GOV-007 | A model below threshold cannot be activated | Enforced in code and in the database | M | 6 | SO3 |
| FR-GOV-008 | A model cannot be approved without a model card and fairness metrics | Across setting, locality, sex and age band | M | 6 | SO4 |
| FR-GOV-009 | Drift and real-world performance are computed per engine and site | Feature PSI, prediction distribution, real-world PPV, acceptance and override rates | M | 7 | SO6 |
| FR-GOV-010 | Rollback to the previous active model is a single operation | No rebuild, no redeploy | S | 6 | SO4 |

## Research tooling (FR-RES)

| ID | Requirement | Acceptance criteria | Pri | Stage | SO |
|---|---|---|---|---|---|
| FR-RES-001 | An eCRF abstracts a medication profile, de-identified at source | Study codes replace identifiers; dates shifted; the shift never leaves the server | M | 1 | SO1 |
| FR-RES-002 | Profiles are assigned to two annotators, each blind to the other | A `GET` by one annotator never returns the other's annotation for that profile | M | 1 | SO2 |
| FR-RES-003 | Annotators record category, PCNE cause, medications, severity and rationale | Against a written annotation manual | M | 1 | SO2 |
| FR-RES-004 | An adjudicator resolves disagreements | Sees both annotations; the adjudicated label is what training uses | M | 1 | SO2 |
| FR-RES-005 | Cohen's κ is computed per category with confidence intervals | Report generated automatically after the 100-profile calibration round | M | 1 | SO2 |
| FR-RES-006 | The dataset splits 70/15/15 stratified by site, with no patient in two sets | Split is stable and idempotent across runs | M | 1 | SO2 |
| FR-RES-007 | Per-category positive counts are reported in a dataset card | A category with too few positives is flagged for `rules_only` | M | 1 | SO3 |
| FR-RES-008 | A site's trial phase and switch-over date are configurable | Drives which outcomes are attributed to control versus intervention | M | 8 | SO5 |
| FR-RES-009 | Outcomes are collected for control periods too | Standardised documentation audit path, separate from platform logs | M | 8 | SO5 |
