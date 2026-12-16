# AI framework specification

Implements ADR-0005. **Build this before any model exists.** The proposal commits to silent-mode
testing, per-category fallback, explanations, override analysis, incident review within 72 hours and
drift monitoring. All of those are properties of the framework, not of a model — bolting them on later
means rebuilding the clinical modules.

## The one rule

> No AI output changes a stored clinical record without a pharmacist's explicit decision, and that
> decision is itself stored.

Everything below exists to make that rule enforceable rather than aspirational.

## Lifecycle

```
            feature extraction (de-identified)
                        │
                 engine inference            ← device (ONNX) or server (FastAPI)
                        │
             ai_suggestion written            ← always, in every mode
                        │
            ┌───────────┴───────────┐
       mode = silent            mode = active
            │                       │
   shown_to_user = false     shown in UI with explanation + confidence
            │                       │
      no decision             pharmacist_decision  (accept | edit | reject + reason)
            │                       │
   silent-mode comparison    clinical record written with source = ai_accepted | ai_edited
            │                       │
            └──────────┬────────────┘
                       │
        feedback dataset · drift metrics · real-world PPV · acceptance/override rates
```

A suggestion record is written **even in `silent` and `off`-adjacent paths where inference ran**.
Without that row there is nothing to compare pharmacists against, and the SO4 silent-mode commitment
cannot be met.

## Engine modes

Set per site, per engine, and for Engine 1 **per DTP category**, via feature flags.

| Mode | Inference | Suggestion stored | Shown to user | Used for |
|---|---|---|---|---|
| `off` | no | no | no | Site opted out; engine suspended after an incident |
| `silent` | yes | yes, `shown_to_user = false` | no | The 4-week safety run; shadow evaluation of a new version |
| `active` | yes | yes, `shown_to_user = true` | yes, with explanation | Normal operation |
| `rules_only` | deterministic layer only | yes, `mode = rules_only` | yes | A category that missed its threshold; a site that declines ML |

Flag keys: `engine.<id>.mode`, and `engine.dtp.mode.category.<1-7>`.

Resolution: per-category flag → per-engine site flag → global default → `off`. **Default is `off`.**
A missing or unreadable flag must never resolve to `active`.

Switching an engine to `off` has to take effect **within minutes** at every site — the proposal
promises suspension on a critical incident. Devices re-read flags on every sync and on app resume,
and a `503`/`engine_suspended` response from the API immediately disables the UI affordance locally.

## `ai_suggestion` — the universal record

Schema: `packages/shared-schema/schemas/ai/ai-suggestion.json`. Table: `ai_suggestions`.

Every engine emits the same envelope regardless of what it does inside:

| Field | Why it exists |
|---|---|
| `engine`, `model_version` | Attribute every output to an exact registered artefact |
| `mode` | Interpret the record correctly in analysis |
| `inputs_hash`, `input_snapshot` | Reproduce any prediction for the TRIPOD+AI report |
| `output` | Engine-specific payload, schema-validated per engine |
| `confidence` | Shown to the user; also the operating-point knob |
| `explanation` | SHAP attributions (1, 2), coding rationale (3), citations (4). **Never null in `active` mode.** |
| `shown_to_user`, `shown_at` | Alert burden, silent-mode comparison |
| `inference_location`, `latency_ms` | On-device performance on the reference tablet |

`input_snapshot` must be de-identified before it is written. Enforce with a test that feeds a payload
containing a name and asserts the stored snapshot does not contain it.

## `pharmacist_decision`

Schema: `packages/shared-schema/schemas/ai/pharmacist-decision.json`.

- Required for every suggestion with `shown_to_user = true`.
- `decision`: `accept` · `edit` (with `edited_output`) · `reject` (with a reason code).
- Closed reason-code list — see `docs/architecture/data-model.md` §6. A free-text-only reject is not
  analysable and the UI must not allow it.
- `time_to_decide_ms` feeds the alert-fatigue analysis: decisions in under about a second are
  reflex dismissals and are reported separately.
- A shown suggestion with **no** decision is an *incomplete workflow*, not a rejection. Count it in its
  own bucket. Imputing a reject would overstate AI harm; imputing an accept would overstate benefit.

## Explanations

| Engine | Explanation payload |
|---|---|
| 1 — DTP | Top SHAP feature attributions, signed, in clinical language ("daily dose 2.4 g exceeds the 2 g ceiling for this indication"), plus any `rule_id` that fired |
| 2 — Interactions | The risk factors that moved the rank (age, creatinine clearance, medication count) and the base KB severity |
| 3 — Pharmacovigilance | For a MedDRA suggestion: the matched source text span, the candidate terms and their scores |
| 4 — Assistant | Citations to the exact curated document and section. An answer with no citation is a refusal. |

Raw feature indices or bare numbers are not explanations. If a pharmacist cannot read it and judge it,
it fails the requirement.

## Model registry and promotion

Table: `model_registry`. Thresholds: `ml/evaluation/thresholds.yaml`.

```
candidate ──(meets thresholds, model card written, sign-off)──▶ approved ──▶ active
                                                                   │
                                     retired ◀──(superseded)───────┤
                                   suspended ◀──(critical incident)┘
```

Gates that must be enforced in code **and** in the database:

1. `passed_thresholds = false` → can never become `approved` or `active`.
2. No `model_card_path` → cannot become `approved`.
3. No `fairness_metrics` across setting / locality / sex / age band → cannot become `approved`.
4. Only one `active` version per engine at a time.
5. Promotion to `active` is audited with the approver's identity.
6. Rollback to the previous `active` version is one operation and needs no rebuild.

## Incidents

Any user raises one from the UI next to any suggestion. `ai_incidents` starts the clock.

- `hours_to_review` is derived and reported; the commitment is ≤ 72 hours.
- Severity `critical` triggers an immediate notification to the AI Co-I and the platform lead and
  offers one-click engine suspension.
- Review outcomes are a closed list: `none`, `engine_suspended`, `threshold_changed`,
  `model_rolled_back`, `knowledge_base_fixed`.
- The incident register is an M&E deliverable; it must be exportable.

## Drift and real-world performance

Computed per engine, per site, on a rolling window into `drift_metrics`:

| Metric | Definition |
|---|---|
| Feature PSI | Population stability index per input feature against the training distribution |
| Prediction distribution | Histogram of scores, compared with validation |
| Real-world PPV | Accepted (or edited) suggestions ÷ suggestions shown |
| Acceptance rate / override rate | Per engine, per DTP category, per site |
| Alert burden per review | Alerts shown ÷ reviews completed — watched for *increase* |

Alerting: PSI above threshold on a key feature, real-world PPV falling below the registered PPV by
more than a set margin, or acceptance rate collapsing at a single site, each raise a flag for human
review. The system proposes; it never silently retrains or re-thresholds itself.

## Fairness

Every evaluation — internal, external and in-production — is reported stratified by:
setting (hospital / community) · locality (urban / riverine) · sex · age band.

A model whose performance in any stratum falls materially below the overall figure cannot be promoted
without an explicit, recorded clinical decision, and the gap goes in the model card's limitations.

## Where inference runs

| Engine | Location | Reason |
|---|---|---|
| 1 — DTP | **Device**, ONNX Runtime Web (server fallback) | Must work with no network |
| 2 — Interactions | **Device**, ONNX Runtime Web | Same |
| 3 — Pharmacovigilance | Server (FastAPI) | NLP/MedDRA models are too large for a mid-range tablet; the form itself queues offline |
| 4 — Assistant | Server, **online only** | Needs the retrieval index; declared online-only in the proposal |

On-device budget for the reference tablet (₦300,000-class Android): engine artefacts together
**≤ 25 MB**, cold inference **< 500 ms**, warm **< 150 ms**, no main-thread block over 50 ms
(run inference in a worker). Record `latency_ms` so these stay honest.

When Engine 3 or 4 is unreachable, the UI degrades to manual entry and says so plainly. It must never
present an empty result as a negative finding.

## Build order inside Stage 6

1. `ai_suggestion` + `pharmacist_decision` tables, schemas, generated types.
2. Mode resolution and feature flags, with `off` as default, and the kill switch.
3. The suggestion/decision UI pattern, once, reused by every module.
4. `rules_only` paths for every DTP category — the fallback exists before the model.
5. Model registry, promotion gates, model card template.
6. Incident log with the 72-hour clock.
7. Drift and fairness pipelines, against a stub model.
8. **Only now** train Engine 1. Then 2, then 3, then 4.

Writing the first model before steps 1–7 is the single most likely way this project misses SO4.
