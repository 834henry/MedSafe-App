# Rules catalogue

The deterministic layer. Built in **Stage 3, before any model**, because the proposal's fallback for a
DTP category that misses its accuracy threshold is "rules only for that category". Rules are also what
makes Engine 1's explanations concrete.

## How a rule works

A rule is a pure function: `(patient, medications, conditions, knowledgeBase) → Finding[]`.

```ts
interface Finding {
  rule_id: string;            // "R-010"
  dtp_category: 1|2|3|4|5|6|7;
  severity: 'minor'|'moderate'|'major'|'life_threatening';
  medication_ids: string[];
  message: string;            // clinical language, names the medicine and the number
  evidence: Record<string, unknown>;  // the values that made it fire
  kb_refs: string[];
}
```

Requirements on every rule:

- **Pure and deterministic.** Same input, same output. No clock, no network, no randomness.
- **Runs on the device**, inside the 200 ms budget for a 15-medication profile.
- **Explains itself.** `message` names the medicine and the actual number; `evidence` carries the
  values so the UI can show the arithmetic.
- **Fails closed.** Missing input (no creatinine, no dose rule for that drug) means the rule
  **does not fire**, and the gap is recorded. A rule must never guess a missing value, and absence
  of a finding must never be presented as "no problem found" — see "Honest silence" below.
- **Registered** in `kb_rules` with a clinical sign-off, so a category can run `rules_only`.
- **Tested** with at least one positive case, one negative case and one missing-data case.

## The catalogue

Severity shown is the default; a rule may raise it from knowledge-base data.

### Category 1 — unnecessary drug therapy

| ID | Rule | Fires when | Severity | Needs |
|---|---|---|---|---|
| R-001 | Therapeutic duplication | Two or more active medicines share an ATC level-4 class (or an explicit duplicate-class pair) | moderate | ATC mapping |
| R-002 | No recorded indication | An active medicine has no `indication_condition_id` and no matching active condition | minor | `kb_drugs.indications`, conditions |
| R-003 | Prescribing cascade | An active medicine's indication matches a known ADR of another active medicine | moderate | curated cascade pairs |

### Category 2 — needs additional therapy

| ID | Rule | Fires when | Severity | Needs |
|---|---|---|---|---|
| R-005 | Untreated condition | An active condition has no active medicine whose indications cover it | moderate | condition → drug-class map |
| R-006 | Missing indicated prophylaxis | A guideline-defined prophylaxis is absent for an active condition | moderate | curated STG rules |

### Category 3 — ineffective drug

| ID | Rule | Fires when | Severity | Needs |
|---|---|---|---|---|
| R-007 | Drug not indicated for the condition | An active medicine is prescribed against a condition its indications do not cover | moderate | conditions, `kb_drugs` |
| R-008 | Dosage form inappropriate | Route or form conflicts with a recorded patient factor (cannot swallow, NG tube) | moderate | patient factors |

### Category 4 — dosage too low

| ID | Rule | Fires when | Severity | Needs |
|---|---|---|---|---|
| R-010 | Daily dose below minimum | `daily_dose_mg` < `kb_dose_rules.min_single_dose_mg × max_doses_per_day` for the population | moderate | `kb_dose_rules` |
| R-011 | Dosing interval too long | `frequency_per_day` below the minimum for that drug and indication | moderate | `kb_dose_rules` |
| R-012 | Duration too short | `duration_days` below the minimum course for the indication | moderate | `kb_dose_rules` |
| R-013 | Interaction reducing exposure | An active pair's mechanism is reduced absorption or induced metabolism | moderate | `kb_interactions` |

### Category 5 — adverse drug reaction

| ID | Rule | Fires when | Severity | Needs |
|---|---|---|---|---|
| R-015 | Allergy or cross-reactivity | An active medicine matches a recorded allergy substance or its cross-reactive class | **life_threatening** | `allergies`, classes |
| R-016 | Absolute contraindication | A recorded condition or patient factor matches `kb_drugs.contraindications` | major | curated structured contraindications |
| R-017 | Contraindicated in pregnancy or lactation | `is_pregnant` or `is_breastfeeding` and the drug is contraindicated | major | pregnancy categories |
| R-018 | Harmful interaction | An active pair's severity is `major` or `contraindicated` | major | `kb_interactions` |
| R-019 | Additive risk-property load | Three or more active medicines share a risk class (`QT_PROLONGING`, `ANTICHOLINERGIC`, `NEPHROTOXIC`, `SEROTONERGIC`, `CNS_DEPRESSANT`, `POTASSIUM_RAISING`) | major | `kb_drug_classes` |

R-019 is the rule that catches the real local pattern — several individually reasonable medicines
adding up to a dangerous total. It is the kind of finding rule-based checkers usually miss.

### Category 6 — dosage too high

| ID | Rule | Fires when | Severity | Needs |
|---|---|---|---|---|
| R-020 | Daily dose above maximum | `daily_dose_mg` > `kb_dose_rules.max_daily_dose_mg` for the population | major | `kb_dose_rules` |
| R-021 | No renal dose adjustment | `creatinine_clearance_ml_min` falls in a `kb_renal_rules` band whose action is not `no_change`, and the dose is unadjusted | major | `kb_renal_rules`, creatinine |
| R-022 | Dosing interval too short | `frequency_per_day` above the maximum | moderate | `kb_dose_rules` |
| R-023 | Duration too long | `duration_days` > `max_duration_days` | moderate | `kb_dose_rules` |
| R-024 | Weight-based dose exceeded | Paediatric mg/kg/day above the ceiling | **life_threatening** | weight, weight-based rules |
| R-025 | Interaction raising exposure | An active pair's mechanism is inhibited metabolism or reduced clearance | major | `kb_interactions` |
| R-026 | Elderly dose caution | Age ≥ 75 and dose above the elderly maximum | moderate | age band, rules |

### Category 7 — non-adherence

| ID | Rule | Fires when | Severity | Needs |
|---|---|---|---|---|
| R-030 | Adherence estimate low | `adherence_estimate` < 0.80 | moderate | recorded estimate |
| R-031 | Regimen complexity | ≥ 5 active medicines, or any medicine dosed four times daily | minor | medications |
| R-032 | Refill gap | Time since the last dispensing exceeds the supply issued | moderate | dispensing records |

### Cross-cutting (reported, not a DTP)

| ID | Rule | Purpose |
|---|---|---|
| R-040 | Drug–food interaction present | Feeds counselling, not a DTP, unless harm is expected |
| R-041 | Herbal co-use flagged | `uses_herbal_medicines` with a drug having known herbal interactions |
| R-042 | Monitoring overdue | A medicine requiring monitoring has no recent result |

## Honest silence

Rules depend on content that will be incomplete for a long time — dose rules and renal rules must be
curated drug by drug. So the engine reports two things, always together:

1. The findings.
2. The **coverage**: which active medicines had no dose rule, no renal rule, no ATC mapping, and which
   patient inputs were missing (no creatinine, no weight).

The UI shows coverage next to the result. "No problems found" where eight of eleven medicines had no
dose rule is a misleading answer, and a pharmacist who trusts it once and is burned will not trust the
platform again. Store coverage on the review so the analysis can separate "clean profile" from
"nothing to check against".

## Ordering and deduplication

- Findings sort by severity, then by whether a prescriber action is needed, then by rule ID.
- The same underlying problem found by two rules is merged, keeping the higher severity and both
  `rule_id`s — reducing alert count is the point of the whole exercise.
- A finding already recorded as a current DTP for that review is suppressed; it must not reappear
  every time the screen is opened.

## Relationship to Engine 1

Rules and the model are complementary, and the hybrid is what the proposal promises:

- Rules catch what is checkable against explicit content: doses, renal thresholds, duplicates,
  contraindications, documented interactions.
- Engine 1 catches patterns that are not in any table — combinations of condition, demography,
  polypharmacy and regimen shape that expert pharmacists flagged during annotation.
- When a rule and the model fire on the same thing, show one finding citing both.
- In `rules_only` mode for a category, only rules run and the UI says so by naming the rule rather
  than a confidence.
