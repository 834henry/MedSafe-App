# Module: `interactions` — drug–drug and drug–food interaction checker

**Stage 3 (rules) · Stage 6 (Engine 2) · offline.**
Requirements: FR-INT-001…008. Content: `docs/architecture/knowledge-base-spec.md`.

## Purpose

Detect interactions in the active regimen and present **the few that matter** in the right order. The
proposal's case against existing checkers is alert fatigue: commercial tools fire so many low-value
alerts that clinicians ignore them. Reducing alert burden is therefore a success criterion, not a
nice-to-have, and "alerts shown per review" is a measured secondary outcome.

## Screens

1. **Interaction panel** in the safety step of the review — ranked alerts, each with severity label
   (never colour alone), mechanism, clinical effect and management advice. Collapsed detail by default.
2. **Alert detail** — the pair, the mechanism, what to do, the evidence level, and, when Engine 2 is
   active, which patient risk factors moved the rank.
3. **Action** — closed list: dismissed · dose adjusted · drug changed · monitoring added · prescriber
   contacted · DTP recorded. Recording nothing means the "interactions acted on" outcome gets no credit,
   so the action step is part of the flow, not an afterthought.
4. **Food and herbal interactions** — surfaced as counselling points, separate from drug–drug alerts.

## Detection

Runs locally against the device knowledge-base snapshot, under 200 ms for 15 medicines.

The crucial design point from the recovered PharmRef data: **a rule may name a drug or a drug class on
either side.** Only 855 of 3,836 extracted candidate pairs resolve to a named drug; the rest name a
class or property (NSAIDs, MAOIs, CYP3A4 inhibitors, QT-prolonging drugs, live vaccines). So detection
expands the patient's medicines to `{drug ids} ∪ {class ids}` and matches pairs symmetrically. A flat
pair table would discard three quarters of the content.

**Only interactions with a clinically reviewed severity generate an alert.** A null severity fails
import. Shipping 3,836 unreviewed pairs would reproduce precisely the alert fatigue this module exists
to fix.

## Engine 2

Ranks, it does not detect. Inputs: base knowledge-base severity, plus patient context — age, creatinine
clearance, number of active medicines, relevant conditions, and the risk classes present.

- On-device ONNX, same budget as Engine 1.
- Learns from override patterns: an alert dismissed as `not_clinically_relevant` across many
  pharmacists should rank lower over time. Retraining is a deliberate, registered, reviewed step — the
  model never silently re-weights itself in production.
- Output ranks and explains; it **never suppresses** a `contraindicated` or `major` alert. Ranking
  changes order and prominence, not existence.
- When Engine 2 is `off` or `rules_only`, alerts are ordered by knowledge-base severity.

## Alert burden

Every alert generated is recorded with `was_shown`. That single field makes three things possible:
alert burden per review, silent-mode comparison of Engine 2's ranking against what pharmacists acted
on, and an honest check that a release has not quietly made the tool noisier.

Watch the metric between releases. A rise needs a recorded reason.

## Events

Publishes `InteractionAlertActed`. Consumes `ReviewStarted`, `MedicationAdded`, `MedicationChanged`.
An interaction that causes a problem is recorded as a DTP of category 4, 5 or 6 with the interaction as
the PCNE cause — an interaction is never a DTP category by itself.

## Done when

- Drug–drug, drug–food and drug–herbal interactions detected offline within budget.
- Class-level rules work; the class-level candidate content is usable.
- No alert reaches a user without a reviewed severity.
- Every generated alert is recorded with whether it was shown.
- Action taken is recorded and queryable.
- Alert burden per review appears on the dashboard.
