# Module: `dtp` — drug therapy problems

**Stage 2 (manual) · Stage 3 (rules) · Stage 6 (Engine 1) · offline.**
Requirements: FR-DTP-001…010. Clinical reference: `docs/clinical/dtp-taxonomy-and-causes.md`.

## Purpose

Record, classify, act on and resolve drug therapy problems. This module produces the **primary trial
outcome** — documented DTPs per pharmacist per month — so documentation quality is the feature, not a
side effect.

## Screens

1. **DTP list for a review** — current DTPs with category, severity, intervention and status. Shows
   superseded versions on request.
2. **Record a DTP** — category (all seven, with one-line definitions in the picker), PCNE cause,
   affected medicines, description, severity, intervention type, free-text intervention.
3. **Findings panel** — proposed findings, embedded in each workup step:
   - rule findings, each naming the medicine, the number and the rule ID,
   - Engine 1 suggestions, with SHAP explanation and confidence, when the category is `active`,
   - the **coverage note**: medicines with no dose rule, no renal rule or no ATC mapping, and missing
     patient inputs.
4. **Prescriber response** — accept or decline an intervention (prescriber role), updating the DTP.
5. **Outcome** — unresolved / resolved / partially resolved / unknown, recorded at follow-up.
6. **Correction** — supersede with a corrected record; never an in-place edit.

## The coverage note is not optional

A findings panel that says nothing where half the regimen had no dose rule is actively misleading. The
panel always shows what was checked and what could not be. A pharmacist who is misled once will not
trust the platform again, and adoption is a measured outcome (≥ 70% weekly active users).

## Engine 1 integration

- Multi-label: each of the seven categories independently present or absent.
- Mode resolved **per category** (`off` / `silent` / `active` / `rules_only`), defaulting to `off`.
- On-device via ONNX in a worker; an `ai_suggestion` is written on every inference, including `silent`.
- Suggestions render through the shared AI suggestion component — accept / edit / reject, no default,
  no auto-accept, no accept-all. Accepting writes the DTP with `source = ai_accepted`; editing writes
  `ai_edited`; rejecting writes nothing clinical but stores the reason.
- A rule and the model firing on the same thing is shown once, citing both.
- In `rules_only`, the UI shows the rule identifier in place of a confidence band.

## `source` — do not default it

`pharmacist` · `rule` · `ai_accepted` · `ai_edited`. The whole effectiveness analysis rests on being
able to separate what a pharmacist found unaided from what the AI proposed. The code path that creates
the record sets it explicitly; a database default would silently destroy the analysis.

## Events

Publishes `DtpRecorded` (with category — category 5 triggers the Yellow Form offer),
`PrescriberResponded` (consumed from messaging), outcome updates.
Consumes `ReviewStarted`, `MedicationAdded`, `MedicationChanged`, `InteractionAlertActed`.

## Append-only

No API path deletes or overwrites a DTP. A correction creates a superseding record with
`supersedes_id`, flipping `is_current`. This preserves the evidence of what the AI proposed versus what
the pharmacist concluded — which is exactly what the TRIPOD+AI reporting needs.

## Done when

- All seven categories recordable with cause, severity, intervention and outcome.
- Rules fire with readable explanations and a coverage note.
- A category can be switched to `rules_only` independently, and the UI reflects it.
- Recording a category-5 DTP offers a pre-filled Yellow Form, with the `dtp` flag on or off.
- Documented DTPs per pharmacist per month is queryable by site, period and `source`, excluding
  training mode.
- Superseding works; no delete or clinical update path exists.
