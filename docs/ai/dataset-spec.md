# Dataset specification

How the Nigerian DTP dataset is built, split and documented. It is the project's most valuable and
least replaceable output: ≥ 3,000 medication profiles, expert double-annotated, κ ≥ 0.70 (SO2).

Governing documents: `docs/research/research-data-tools-spec.md` (the tooling),
`docs/clinical/dtp-taxonomy-and-causes.md` (the labels), `docs/modules/annotation.md` (the module).

## Source

Retrospective abstraction of medication profiles for adult patients on **≥ 2 medicines**, across
outpatient, inpatient and community settings, sampled systematically at random within each facility over
the preceding 12 months, stratified by setting. Target mix: about 2,000 hospital, 1,000 community.

Why ≥ 3,000: to yield **≥ 100 positive examples for the less frequent DTP categories**. The sample size
is a modelling requirement, not a round number — if a category still falls short, that is a finding and
the category goes to `rules_only`.

## De-identification at source

Before a profile is stored at all:

| Identifier | Treatment |
|---|---|
| Names, addresses, hospital numbers, phone | Replaced with a study code |
| Dates | **Shifted** by a per-patient offset held only on the server (`patients.date_shift_days`) |
| Date of birth | Reduced to year of birth, and to an age band for analysis |
| Free text | Screened for stray identifiers before storage; flagged for human check |

The date shift preserves intervals (onset latency, duration, interval between visits) while breaking
linkage to a real encounter. The offset never leaves the server and never appears in an export.

Rule: the abstraction tool must make it **impossible** to store an identifier in `audit_profiles`, not
merely discouraged. Validate on write.

## Standardisation

| Field | Standard |
|---|---|
| Medicines | WHO ATC code + generic name from the Nigerian EML |
| Diagnoses | ICD-10 |
| Doses | Normalised to standard units — `daily_dose_mg`, `frequency_per_day` |
| Reactions (if present) | MedDRA, once licensed |

ATC mapping for all 931 formulary medicines is a prerequisite, not a by-product. Engine 1's features
depend on it, and PharmRef does not carry ATC codes.

## Annotation

- **Two clinical pharmacists per profile, independently, each blind to the other.**
- Seven Cipolle categories + PCNE v9.1 cause codes, against a **written annotation manual**.
- Multiple DTPs per profile; "no DTP found" is an explicit recorded answer.
- Each annotation records severity, affected medicines, rationale and the annotator's confidence.
- A **senior clinical pharmacist adjudicates** disagreements; the adjudicated label is the label.

### Agreement

- Cohen's κ **per category**, with confidence intervals, computed automatically by the tool.
- Threshold **κ ≥ 0.70** per category. Below that: revise the manual, retrain annotators, repeat the
  calibration round.
- A **100-profile calibration round** before the main run — the Stage 1 exit criterion.
- Report observed and expected agreement alongside κ. κ is sensitive to prevalence, and a rare category
  can show a low κ with high raw agreement; say so rather than letting the number mislead.

## Splits

**Site-stratified 70 / 15 / 15** train / validation / test, with **no patient in more than one set**.

Requirements on the split:
- **Stable and idempotent** — the same input produces the same assignment on every run. Derive it from a
  hash of the patient's stable ID with a fixed salt, not from a shuffle with a loose seed.
- Stratified by site **and** by setting, so the test set is not accidentally all hospital profiles.
- Per-category positive counts reported for each split.
- Leakage test in CI: assert the intersection of patient IDs across splits is empty.

The Ekiti sites are **not** in this split. They are the external validation set (SO6), held entirely
separate, and the model must never be trained, tuned or thresholded on them. Touching the external set
before the final evaluation would void the "AUROC drop ≤ 0.05" claim.

## Dataset card

Every released dataset version ships a card in `ml/` recording:

- Version, date, provenance, how profiles were sampled.
- Counts: profiles, by site type and locality; medications per profile distribution.
- **Per-category positive counts**, per split.
- κ per category with CIs, and which categories met 0.70.
- Demographics by sex and age band, so the fairness analysis has denominators.
- Known gaps: categories with too few positives, medicines with no ATC mapping, missing clinicals
  (creatinine, weight) and how often.
- The exact de-identification applied.

The gaps section matters as much as the counts. A model card that claims a performance figure on a
category with 40 positives, without saying so, is misleading rather than wrong.

## Feedback dataset

Once live, `ai_suggestion` + `pharmacist_decision` pairs form a second dataset: what the model proposed
and what a pharmacist concluded. It is how Engines 1 and 2 improve.

Handle it carefully:
- It is **not** equivalent to the annotated dataset. Pharmacists decide under time pressure, see the
  model's suggestion first, and may be anchored by it. Label quality is lower and biased toward agreement.
- Suggestions never shown (`silent` mode) are the cleaner signal, because there is no anchoring.
- An undecided suggestion is not a negative label. Exclude it; never impute.
- Retraining on feedback is a registered, reviewed, threshold-gated step — the same gates as any model.
  No continuous online learning.

## Storage and governance

- **Research data is never committed to the repository.** `ml/data/` is git-ignored.
- Encrypted institutional servers, daily backups, named-person access.
- Retention 5 years; de-identified sharing under a data-use agreement.
- The dataset is an output in its own right (a national resource for benchmarking pharmaceutical AI),
  so version it, card it, and keep it citable.
