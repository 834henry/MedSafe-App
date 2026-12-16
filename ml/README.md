# Machine learning

```
data/          raw/ interim/ processed/ — NEVER committed (gitignored); lives on the encrypted research server
pipelines/     01_import_annotations → 02_features → 03_split (site-stratified 70/15/15) → 04_train → 05_evaluate → 06_export_onnx
evaluation/    metrics (AUROC, sensitivity, PPV, F1, calibration), fairness by subgroup, bootstrap CIs, TRIPOD+AI checklist
registry/      model metadata (registry.json) — artefacts stored outside git
notebooks/     exploration only; anything reused moves into pipelines/
```
Acceptance thresholds are in `evaluation/thresholds.yaml` and are checked automatically before a model can be registered.
