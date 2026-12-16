# Engine 2 — interaction prioritisation

**Stage 6 · on-device (ONNX Runtime Web).**

## What it does, and does not do

It **ranks** interaction alerts. It does **not** detect them — detection is deterministic, against the
reviewed knowledge base (`docs/modules/interactions.md`).

The problem it solves is named in the proposal: rule-based checkers fire so many low-value alerts that
clinicians override most of them, including important ones. The measured outcome is **alert burden per
review**, where lower is better, alongside the proportion of alerts acted on.

## Hard constraint

**Ranking changes order and prominence. It never suppresses.** A `contraindicated` or `major`
knowledge-base alert is always shown, wherever the model puts it. A model that hides a severe
interaction to improve a burden metric would be a patient-safety failure dressed as an improvement.

## Inputs

**Alert:** knowledge-base severity, mechanism class, evidence level, ONC high-priority flag, onset
(rapid/delayed), whether either side matched by class rather than by drug.

**Patient context:** age band, sex, creatinine clearance band, eGFR, hepatic impairment where recorded,
number of active medicines, relevant active conditions, pregnancy, breastfeeding, herbal use.

**Pair context:** whether either drug has a narrow therapeutic index, whether either is being started
now versus established, overlapping risk classes, how many other alerts this review already has.

**Setting:** hospital or community, urban or riverine (a riverine patient may not be reviewable again
soon, which raises the value of acting now).

**Learned from overrides:** the historical acceptance and dismissal pattern for this pair and this
mechanism class, aggregated — never a single pharmacist's behaviour, which would both overfit and
create a surveillance dynamic nobody agreed to.

## Model

Start simple and keep it explainable:

1. **Risk-weighted scoring function** — a transparent weighted sum over the inputs above, with weights
   set by the clinical team. Ship this first. It is defensible, needs no training data, and is the
   `rules_only` behaviour for this engine.
2. **Learning-to-rank** — once enough `interaction_alerts` and action records exist, a gradient-boosted
   ranker (LambdaMART-style) trained on whether an alert was acted on.

Target label: `action_taken != 'dismissed'` and not a sub-second dismissal. Reflex dismissals — decided
in under about a second — are recorded separately and excluded from the positive class; they measure
fatigue, not clinical judgement.

Do not start at step 2. Until the trial generates action data there is nothing to learn from, and a
scoring function the clinical team wrote is more trustworthy than a model fitted to a few hundred rows.

## Evaluation

Ranking metrics, not classification: **NDCG@5**, precision@3, mean reciprocal rank of the first
acted-on alert.

Operational metrics that decide whether it ships:

| Metric | Direction |
|---|---|
| Alerts shown per review | lower |
| Proportion of shown alerts acted on | higher |
| Severe alerts (major/contraindicated) acted on | higher, and never worse than the rules baseline |
| Reflex dismissal rate | lower |
| Time to first action in a review | lower |

**The safety check that gates release:** no severe alert that pharmacists acted on under the rules
baseline may be ranked so low that it is acted on less often. Verify this in silent mode before the
engine is shown to anyone.

Fairness strata as for Engine 1: setting, locality, sex, age band.

## Silent mode first

Engine 2 runs `silent` during the four-week safety run. Its ranking is recorded and compared against
what pharmacists actually acted on from the severity-ordered list. Only if the comparison shows the
ranking would not have buried anything important does it go `active`.

## Explanations

Name the factors that moved the rank, in clinical terms:

> "Ranked first: contraindicated pair; creatinine clearance 28 mL/min; patient on 11 medicines;
> both drugs prolong the QT interval."

The base knowledge-base severity is always shown, so a pharmacist can see when the model has promoted
something above its nominal severity and judge whether it was right.

## Deployment

On-device ONNX, inside the shared ≤ 25 MB budget with Engine 1. Falls back to severity ordering when
the artefact is missing, the mode is `rules_only`, or inference fails. Registered and gated like every
other model; retraining on override data is a deliberate, reviewed, registered step.
