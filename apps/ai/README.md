# AI service — FastAPI

Created by `scripts/bootstrap.sh`. Internal only; called by the API with a service token. Receives pseudonymised data only.

## Planned structure
```
app/
├── main.py
├── core/            config, auth (service token), logging, model registry client
├── engines/
│   ├── base.py      Engine interface: predict() → AiSuggestion; explain(); modes
│   ├── dtp/         Engine 1: features, rules layer, GBM model, SHAP, ONNX export
│   ├── interactions/Engine 2: risk-weighted ranking, override learning
│   ├── pharmacovigilance/ Engine 3: MedDRA coding, Naranjo, PRR/ROR signals
│   └── assistant/   Engine 4: retrieval index, grounded answers, refusal policy
└── api/             /v1/engines/{engine}/predict, /v1/health, /v1/models
```
Training code lives in `ml/pipelines`; this service only loads registered, approved models.
