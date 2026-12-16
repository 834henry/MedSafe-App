# e-Yellow Form field specification

The electronic NAFDAC Yellow Form. Schema:
`packages/shared-schema/schemas/pharmacovigilance/yellow-form.json`.

**The field set is not finally settled.** Activity A6 commits to agreeing the fields with the NAFDAC
National Pharmacovigilance Centre at a co-design workshop (by M7), and A1 to the agreements that make
that possible. What follows is the working set, built from the paper Yellow Form and from ICH E2B(R3)
so that later direct transmission needs no remodelling. Treat every field as draft until the NPC
sign-off is recorded in `docs/governance/`.

Two engineering consequences of that uncertainty:
1. Field definitions come from the schema, and the form **renders from the schema**. A field added
   after the NPC workshop must not require a UI rewrite.
2. The export format is a separate, swappable adapter. The interim deliverable is an export in the
   format NPC accepts; direct API submission and E2B(R3) are future work (ADR-0006).

## A. Patient

| Field | Type | Required | Notes |
|---|---|---|---|
| `patient_study_code` | string | yes | Pseudonym. Direct identifiers never enter this record. |
| `patient_initials` | string | NPC-dependent | Ask at the workshop. If NPC requires it, store in the restricted identifier path, not here. |
| `sex` | enum | yes | female / male / other / unknown |
| `age_value` + `age_unit` | number + enum | yes | years / months / days. Neonatal reports need days. |
| `weight_kg` | number | no | Needed to judge dose-related reactions |
| `height_cm` | number | no | — |
| `is_pregnant` | boolean | conditional | Required if sex is female and of childbearing age |
| `relevant_history` | text | no | Comorbidities, prior reactions, renal/hepatic impairment |

## B. Suspected medicine(s) — array, at least one

| Field | Type | Required | Notes |
|---|---|---|---|
| `kb_drug_id` | string | no | Links to the knowledge base when picked from it |
| `generic_name` | string | yes | — |
| `brand_name` | string | no | Important locally for quality-related signals |
| `atc_code` | string | no | Auto-filled from the knowledge base |
| `manufacturer` | string | no | — |
| `batch_or_lot_number` | string | no | **Ask the NPC to treat as important** — substandard and falsified medicines are a real local concern and the batch is the only way to trace them |
| `nafdac_registration_number` | string | no | — |
| `dose_value`, `dose_unit`, `route`, `frequency` | mixed | yes (dose, route) | Pre-filled from the medication record |
| `therapy_start_date`, `therapy_stop_date` | date | start yes | — |
| `indication` | string | yes | Why it was given |
| `action_taken` | enum | yes | drug_withdrawn / dose_reduced / dose_increased / dose_not_changed / unknown / not_applicable |
| `dechallenge` | enum | yes | reaction_abated / reaction_continued / not_applicable / unknown |
| `rechallenge` | enum | yes | reaction_recurred / did_not_recur / not_rechallenged / unknown |
| `causality_role` | enum | yes | suspect / concomitant / interacting |

`dechallenge` and `rechallenge` are here because they are Naranjo questions 3 and 4. Capturing them in
the medicine block means the Naranjo score can be part-computed rather than asked twice.

## C. Concomitant medicines — array

`generic_name`, `dose`, `route`, `start_date`, `stop_date`, `indication`.
Pre-filled from the patient's active medication list — one of the main reasons an in-workflow form
produces more complete reports than a paper one.

## D. Reaction

| Field | Type | Required | Notes |
|---|---|---|---|
| `reaction_text` | text | yes | The reporter's own words. **Never overwritten by the AI.** |
| `meddra_llt_code`, `meddra_llt_term` | string | no | Lowest Level Term |
| `meddra_pt_code`, `meddra_pt_term` | string | no | Preferred Term — the level used for PRR/ROR |
| `meddra_version` | string | conditional | Required whenever a code is present |
| `meddra_coded_by` | enum | yes when coded | `ai` / `human` / `ai_edited` — the Engine 3 audit trail |
| `onset_date` | date | yes | — |
| `onset_latency_hours` | number | no | Derived from therapy start |
| `stop_date` | date | no | — |
| `duration` | derived | — | — |
| `severity` | enum | yes | mild / moderate / severe |
| `outcome` | enum | yes | recovered / recovering / not_recovered / recovered_with_sequelae / fatal / unknown |
| `seriousness_criteria` | multi-select | yes if serious | death / life_threatening / hospitalisation / prolonged_hospitalisation / disability / congenital_anomaly / other_medically_important |
| `is_serious` | boolean | derived | True if any criterion is set |
| `treatment_given` | text | no | What was done about it |
| `relevant_tests` | text | no | Laboratory results supporting the reaction |

## E. Causality (Naranjo)

`naranjo_answers`: an array of 10 `{question_id, answer: yes|no|unknown, score}`.
`naranjo_score`: integer −4 to 13. `naranjo_category`: `definite` (≥ 9) / `probable` (5–8) /
`possible` (1–4) / `doubtful` (≤ 0).

Engine 3 pre-answers what it can from the structured record (questions on dechallenge, rechallenge,
alternative causes, timing) and leaves the rest. **The pharmacist confirms every answer**; the score is
never submitted on the AI's unconfirmed answers. Each pre-answer is an `ai_suggestion` and takes a
decision like any other.

Formal causality assessment remains NPC's function. Our score is a reporting aid, and the UI must say so.

## F. Reporter

| Field | Type | Required |
|---|---|---|
| `reporter_name` | string | yes |
| `reporter_profession` | enum | yes — pharmacist / physician / nurse / other |
| `reporter_phone`, `reporter_email` | string | at least one |
| `reporter_facility` | string | yes |
| `reporter_pcn_number` | string | no |
| `report_date` | date | yes |
| `wants_feedback` | boolean | no |

The reporter is a named health professional, not a patient — this is identifiable staff data under
NDPA and is access-controlled accordingly.

## G. Report metadata

`report_type` (`initial|follow_up`), `parent_report_id`, `site_id`, `review_id`, `dtp_id`,
`status` (`draft|queued|submitted|acknowledged|rejected`), `completeness_score`,
`missing_required_fields`, `submitted_at`, `npc_acknowledgement_reference`, `npc_acknowledged_at`,
`export_batch_id`, `ai_suggestion_id`.

## Completeness scoring

`completeness_score` = required fields present ÷ required fields applicable, with the four WHO minimum
criteria weighted heaviest: **an identifiable patient, an identifiable reporter, a suspect medicine,
and a reaction.** A report missing any of those is not a valid report and cannot be submitted.

Show the score live as the form is filled, with the missing fields named. Report completeness is a
stated secondary outcome, so make it visible rather than discovering it at analysis.

## Submission

1. `draft` — editable, offline, autosaved.
2. Validate → `completeness_score`, `missing_required_fields`.
3. `queued` — submitted by the pharmacist; immutable from here. Queues offline and survives restart.
4. `submitted` — delivered in the NPC-agreed export batch.
5. `acknowledged` — the NPC reference recorded by `npc_liaison`. **This is the KPI evidence.**
6. `rejected` — NPC declined; reason recorded; a follow-up report may correct it.

A correction after `queued` is a **follow-up report** with `parent_report_id`, never an edit. This
matches regulatory practice and keeps the record append-only.

## Signal detection

Aggregate only, in `signal_statistics`: per (drug ATC, MedDRA PT) over a window, the 2×2 counts and
PRR and ROR with confidence intervals and χ².

Guard rails: minimum case count before a ratio is displayed at all (small numbers produce nonsense
ratios); the dashboard is visible only to `researcher` and `npc_liaison`; and the wording must make
clear this is a **signal for investigation, not evidence of causation**. The national centre, not this
platform, decides what a signal means.
