# DTP taxonomy, causes and label definitions

The seven Cipolle categories are the project's clinical backbone: they are the DTP data model, the
labels annotators assign, the classes Engine 1 predicts, and the unit of the primary trial outcome.
PCNE v9.1 supplies the *cause* beneath the category.

Category codes are **stable integers**. Never renumber them — annotations, models and published
results all reference them.

## The seven categories

Decided by the Pharmacotherapy Workup, in this order. Stop at the first question that fails.

| # | Code | Category | The question it answers | Typical examples |
|---|---|---|---|---|
| 1 | `unnecessary_drug_therapy` | Unnecessary drug therapy | Is there a valid indication? | Duplicate therapy; no indication; treating an avoidable ADR of another drug; non-drug therapy more appropriate; addictive or recreational use |
| 2 | `needs_additional_therapy` | Needs additional drug therapy | Is any condition untreated? | Untreated hypertension; no prophylaxis where indicated; synergistic therapy needed |
| 3 | `ineffective_drug` | Ineffective drug | Is this the right drug? | Resistant organism; dosage form inappropriate; not effective for the condition; a more effective option exists |
| 4 | `dosage_too_low` | Dosage too low | Is the dose enough? | Dose below range; interval too long; duration too short; interaction reducing exposure; wrong administration |
| 5 | `adverse_drug_reaction` | Adverse drug reaction | Is it causing harm? | Allergy; unsafe for the patient; interaction causing harm; dose administered or changed too rapidly; contraindication present |
| 6 | `dosage_too_high` | Dosage too high | Is the dose too much? | Dose above range; interval too short; duration too long; interaction raising exposure; no renal/hepatic adjustment |
| 7 | `non_adherence` | Non-adherence | Is the patient taking it? | Cannot afford; does not understand; prefers not to; forgets; cannot swallow or administer; product unavailable |

**Category 5 is special.** A category-5 DTP may be a reportable adverse drug reaction. Recording one
publishes `DtpRecorded{category: 5}`, and the pharmacovigilance module offers a pre-filled e-Yellow
Form. This single link is what turns ADR reporting from a separate chore into a by-product of the
review, and is the mechanism behind the ≥ 3-fold reporting KPI.

## Distinctions annotators and the model confuse

Write these into the annotation manual and the model's label definitions, because they decide κ:

- **Category 4 vs 3.** Too little of the right drug is 4. The wrong drug at any dose is 3.
- **Category 6 vs 5.** Too much drug with no harm yet observed is 6. Harm observed is 5. If an
  excessive dose has already caused harm, record **both** — they are separate problems with separate
  interventions.
- **Category 1 vs 3.** No indication at all is 1. A real indication treated with the wrong agent is 3.
- **Category 2 vs 4.** A missing *medicine* is 2. An existing medicine at too low a dose is 4.
- **Interactions.** An interaction is never a category by itself. It is the *cause* of a 4, 5 or 6.
  Record the resulting problem and give the interaction as the PCNE cause.
- **Category 7 vs anything.** Non-adherence is 7 even when it produces treatment failure. Do not
  record the failure as 3 unless the drug would be wrong even if taken correctly.

## PCNE v9.1 cause codes

The project uses the PCNE **cause** axis under each category. Store the code as given
(`C1.1`, `C3.2`, …) in `pcne_cause_code`. Groups:

| Group | Domain |
|---|---|
| C1 | Drug selection |
| C2 | Drug form |
| C3 | Dose selection |
| C4 | Treatment duration |
| C5 | Dispensing |
| C6 | Drug use / administration process |
| C7 | Patient related |
| C8 | Patient transfer related |
| C9 | Other |

Do not invent codes. The authoritative list goes into `packages/knowledge-base/mappings/pcne-v9.1.json`
as part of Stage 1, transcribed from the PCNE classification by a clinical team member and signed off.
Until that file exists, the field stays nullable and the UI offers free text alongside it.

## Severity

`minor` · `moderate` · `major` · `life_threatening`.

Severity describes the **potential consequence if unresolved**, not how upset anyone is. It drives
follow-up priority and Engine 2's ranking, and it is reported in outcomes — so it needs a written
definition in the annotation manual with worked examples, and it is included in the κ calculation.

## Intervention types

Closed list, so interventions are countable:

`no_intervention` · `patient_counselling` · `dose_adjustment_proposed` · `drug_change_proposed` ·
`drug_stopped_proposed` · `drug_added_proposed` · `monitoring_proposed` · `referral` ·
`prescriber_contacted` · `adherence_support` · `adr_reported`.

Paired with `prescriber_response` (`pending|accepted|declined|not_applicable`) this gives the
"interventions accepted by prescribers" secondary outcome.

## Outcome

`unresolved` · `resolved` · `partially_resolved` · `unknown`.

`unknown` is legitimate and common — the patient may not return. Do not let the UI nudge toward
`resolved`; an inflated resolution rate would be a worse outcome for the study than an honest `unknown`.

## What Engine 1 predicts

A **multi-label** problem: for one medication profile, each of the seven categories independently
present or absent. A patient commonly has several DTPs across different categories.

- One model with seven outputs, or seven binary heads — the choice is the AI Co-I's. Either way the
  mode and threshold are tracked **per category**, because the proposal's fallback is per category.
- The label for training is the **adjudicated** annotation, never a single annotator's.
- Rare categories are the hard part: the audit was sized at ≥ 3,000 profiles specifically to give
  ≥ 100 positive examples for the less frequent categories. Report per-category positive counts in the
  dataset card; a category with too few positives goes to `rules_only` and that is a legitimate outcome,
  not a failure to hide.

## Engineering rules

1. Store the integer code and the symbolic name together; never persist the display label.
2. The taxonomy lives in `packages/shared-schema/schemas/dtp/dtp-taxonomy.json` and nowhere else.
3. A DTP is append-only. Reclassification creates a superseding record — which preserves the evidence
   of what the AI proposed versus what the pharmacist concluded.
4. `source` (`pharmacist|rule|ai_accepted|ai_edited`) is never defaulted. The entire effectiveness
   analysis depends on it.
