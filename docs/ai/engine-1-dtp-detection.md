# Engine 1 — DTP detection

**Stage 6 · on-device (ONNX Runtime Web) · the engine the project's headline KPI depends on.**

| Gate | Value |
|---|---|
| AUROC | ≥ 0.80 |
| Sensitivity at PPV ≥ 0.50 | ≥ 0.80 |
| External AUROC drop (Ekiti) | ≤ 0.05 |
| Failure consequence | That DTP category runs `rules_only` |

Thresholds are per category and are pre-specified in `ml/evaluation/thresholds.yaml`. They were
declared before data collection; do not move them to make a model pass.

## Task

**Multi-label binary classification.** For one medication profile, is each of the seven DTP categories
present? A patient commonly has several DTPs in different categories, so this is not one multi-class
choice. One model with seven outputs or seven binary heads — the AI Co-I decides; the mode and operating
threshold are tracked per category either way, because the fallback is per category.

Labels are the **adjudicated** annotations.

## Approach, in order

The proposal commits to a hybrid of rules and gradient boosting, with the rules also serving as the
fallback. Build in this order and keep each step's results:

1. **Rules only** (Stage 3) — the deterministic baseline. Measure its sensitivity and PPV per category.
   This is the number the model must beat to justify itself.
2. **Logistic regression** — the interpretable baseline the proposal names. Reported, not skipped.
3. **Gradient-boosted trees** (XGBoost or LightGBM) — the expected production model. Tabular medication
   data is what these are good at.
4. **Hybrid** — rule outputs as additional features, so the model learns when a rule is and is not
   informative.

Report all four per category. A model that does not beat rules on a category should not replace rules
on that category.

## Features

Derived only from the de-identified profile. Group them so the explanation is readable.

**Patient:** age band, sex, weight, creatinine clearance band, eGFR where present, pregnancy,
breastfeeding, herbal use, number of active conditions, condition groups (ICD-10 chapter level).

**Regimen:** number of active medicines, ATC level-1 and level-4 class counts, duplicate-class count,
polypharmacy flag, number of distinct dosing frequencies, highest frequency per day, any PRN,
mean and max duration, route mix.

**Per-medicine, aggregated:** dose relative to the knowledge-base range (ratio, and a flag for
out-of-range), dose relative to the weight-based ceiling, renal-adjustment-needed count, risk-class
membership counts (`QT_PROLONGING`, `ANTICHOLINERGIC`, `NEPHROTOXIC`, `SEROTONERGIC`,
`CNS_DEPRESSANT`, `POTASSIUM_RAISING`), narrow-therapeutic-index count.

**Interaction:** counts of detected interactions by severity, contraindicated-pair flag.

**Indication coverage:** medicines with no recorded indication; conditions with no covering medicine.

**Rule signals (hybrid only):** which rules fired.

**Context:** setting (hospital/community), locality (urban/riverine).

### Features that must not be used

- Anything identifying: name, hospital number, exact dates, study code, free text containing them.
- The annotator's own fields — rationale, confidence. Training on those leaks the label.
- Site identity as a raw feature. Setting and locality are legitimate and are fairness strata; site ID
  would let the model learn "this hospital documents more DTPs", which is a documentation artefact, not
  clinical signal, and would collapse on external validation.

Feature derivation must be the **same code path** at training and inference, or the model will be
served features it was never trained on. Put the derivation in `apps/ai` and compile the device version
from the same definition.

## Class imbalance

The rare categories are the whole difficulty. The ≥ 3,000-profile target exists to give ≥ 100 positives
for them, and some categories may still fall short.

- Report per-category prevalence and positive counts before any metric.
- Handle imbalance with class weights or threshold tuning on the **validation** set, never the test set.
- Do not synthesise minority examples (SMOTE and relatives) for a clinical model intended for
  regulatory-grade reporting — invented patients are hard to defend in a TRIPOD+AI report.
- A category with too few positives is reported as such and runs `rules_only`. That is a legitimate,
  documented outcome.

## Evaluation

On the held-out test set, per category and overall:

AUROC (with bootstrap 95% CI) · AUPRC (more informative than AUROC at low prevalence) · sensitivity ·
specificity · PPV · NPV · F1 · **calibration slope and intercept** with a calibration plot ·
decision-curve or net-benefit analysis at the intended operating point.

Calibration is explicit in the proposal's analysis plan and is routinely skipped. A model with good
discrimination and bad calibration shows confidence values a pharmacist cannot trust, which defeats the
whole human-in-the-loop design.

### Operating point

Chosen on validation to meet **sensitivity ≥ 0.80 at PPV ≥ 0.50**, per category, then frozen before the
test set is touched. Record the chosen threshold in the model registry — the same artefact at a
different threshold is a different model clinically.

### Fairness

Every metric repeated by setting · locality · sex · age band, with CIs. A stratum materially below the
overall figure blocks promotion without a recorded clinical decision, and the gap goes in the model
card's limitations.

### External validation

The two Ekiti sites, never touched before this point. Report the same metric set and the **AUROC drop**
against internal. Drop ≤ 0.05 is the commitment; a larger drop is reported honestly as a transferability
limitation and triggers recalibration rather than being hidden.

## Explanations

**SHAP** values per prediction, rendered as clinical language, not feature names:

> "Daily dose 2,400 mg exceeds the 2,000 mg maximum for this indication (+0.31) · creatinine clearance
> 34 mL/min with no dose adjustment (+0.22) · 9 active medicines (+0.08)"

Rules:
- Top contributors only; signed; each mapped to a readable phrase by a maintained lookup.
- Any `rule_id` that fired is shown alongside, because a rule is a better explanation than an attribution.
- An explanation is **never null in `active` mode** — a suggestion a pharmacist cannot interrogate fails
  the proposal's explainability requirement.
- Compute SHAP on-device with the ONNX model, or precompute the mapping so it stays within the latency
  budget.

## Deployment

- Export to ONNX; verify parity between the Python model and the ONNX artefact on the whole test set
  (identical predictions to a tight tolerance), and keep that as a CI check.
- Artefact budget: Engines 1 and 2 together **≤ 25 MB**. Cold inference < 500 ms, warm < 150 ms, in a
  Web Worker.
- Registered in `model_registry` with metrics, fairness metrics, the operating threshold, the training
  dataset version, the git commit, and a model card. `passed_thresholds = false` can never be `active`.
- Server-side inference exists as a fallback for devices that cannot run ONNX, but the device path is
  the primary one — offline operation is the point.

## Monitoring

Feature PSI per feature, prediction distribution, real-world PPV (accepted or edited ÷ shown),
acceptance and override rates per category and site, latency.

A drift flag raises a human review. The system never silently retrains or re-thresholds itself.
