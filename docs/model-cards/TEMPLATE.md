# Model card — Engine N, version X.Y.Z

Required before a model can be `approved` (FR-GOV-008). Follows TRIPOD+AI reporting.
A model with no card, or with the fairness section unfilled, cannot be activated.

## 1. Model details

| Field | Value |
|---|---|
| Engine | dtp / interactions / pharmacovigilance / assistant |
| Version | |
| Type | e.g. gradient-boosted trees, multi-label |
| Trained on | dataset version |
| Git commit | |
| Trained | date |
| Artefact | ONNX URI, size (MB), checksum |
| Inference location | device / server |
| Developed by | name, role, institution |
| Registry entry | `model_registry.id` |

## 2. Intended use

- **What it is for:** …
- **Who uses it:** e.g. licensed pharmacists during a comprehensive medication review
- **What it outputs:** …
- **How the output is used:** advisory only; accept / edit / reject by the pharmacist, recorded
- **Out of scope:** list explicitly, e.g. paediatric profiles under 12; patients without a recorded
  creatinine; diagnosis; any use without pharmacist review

## 3. Training data

| Field | Value |
|---|---|
| Source | de-identified Nigerian medication profiles, Bayelsa State |
| Dataset version | |
| Profiles | total; by site type; by locality |
| Labelling | two independent clinical pharmacists, adjudicated |
| Agreement | κ per category with CIs |
| Split | site-stratified 70/15/15, no patient in two sets |
| Per-category positives | train / validation / test |
| De-identification | study codes, date shifting, year of birth only |
| Known gaps | categories with few positives; medicines without ATC mapping; missing clinicals |

## 4. Performance — internal test set

Per category and overall, with bootstrap 95% CIs.

| Category | n pos | AUROC | AUPRC | Sens | Spec | PPV | NPV | F1 | Cal. slope | Cal. intercept |
|---|---|---|---|---|---|---|---|---|---|---|

Operating threshold per category: … (chosen on validation, frozen before the test set was used)

Calibration plot: path. Decision curve: path.

**Baselines for comparison (required):** rules-only, and logistic regression, same metrics.
State plainly whether the model beats rules on each category.

## 5. Fairness

Every metric repeated by stratum, with CIs and denominators.

| Stratum | n | AUROC | Sens | PPV | Calibration |
|---|---|---|---|---|---|
| Hospital | | | | | |
| Community | | | | | |
| Urban | | | | | |
| Riverine | | | | | |
| Female | | | | | |
| Male | | | | | |
| 18–39 / 40–59 / 60–74 / 75+ | | | | | |

Any stratum materially below the overall figure: state it here and in §8, and record the clinical
decision that allowed promotion despite it.

## 6. External validation

| Field | Value |
|---|---|
| Sites | 2 Ekiti sites (never used in training, tuning or thresholding) |
| Profiles | |
| AUROC internal → external | …  → … (drop: …; commitment ≤ 0.05) |
| Recalibration applied | yes/no; method |
| Interpretation | |

## 7. Thresholds and gate

| Gate | Required | Achieved | Pass |
|---|---|---|---|
| AUROC | ≥ 0.80 | | |
| Sensitivity at PPV ≥ 0.50 | ≥ 0.80 | | |
| External AUROC drop | ≤ 0.05 | | |

Categories failing the gate, and therefore running `rules_only`: …

## 8. Limitations

Be specific and unflattering. This section is the most read and the most useful.

- Categories with too few positives for a reliable estimate: …
- Dependence on knowledge-base coverage (dose rules, renal rules, ATC mapping) and what happens when it
  is absent: …
- Populations under-represented or excluded: …
- Documentation artefacts the labels may encode: …
- Known failure modes observed in silent mode: …
- What the model cannot see (free-text notes, laboratory trends, social context): …

## 9. Explanations

Method (e.g. SHAP), how attributions are rendered in clinical language, and known cases where the
explanation is unhelpful or misleading.

## 10. Safety and governance

| Field | Value |
|---|---|
| Silent-mode run | dates; profiles; agreement with pharmacists' independent judgements |
| Incidents during silent mode | number, severity, outcomes |
| Fallback | `rules_only` per category |
| Kill switch | mode set to `off` per site, effective within minutes |
| Monitoring | feature PSI, prediction distribution, real-world PPV, acceptance/override rates |
| Rollback | previous active version, no rebuild |
| Review cadence | and who is responsible |

## 11. Approval

| Field | Value |
|---|---|
| Thresholds met | yes/no |
| Clinical sign-off | name, role, date |
| AI/data-science sign-off | name, role, date |
| Approved for | sites, modes, categories |
| Date activated | |

## 12. Citation and provenance

How to cite this model and its dataset; the ADRs it depends on; the corpus version (Engine 4).
