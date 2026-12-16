# API — Laravel

Created by `scripts/bootstrap.sh`. Versioned REST under `/api/v1`.

## Planned structure
```
app/
├── Core/                 Auth, Sites, Roles, FeatureFlags, Audit, Sync
└── Modules/
    ├── Annotation/       Stage 1: profiles, annotations, adjudication, kappa
    ├── Patients/
    ├── Medications/
    ├── Reviews/          comprehensive medication review (Pharmacotherapy Workup)
    ├── Dtp/
    ├── Interactions/
    ├── Pharmacovigilance/
    ├── Messaging/
    ├── Analytics/
    └── AiGovernance/     suggestions, decisions, engine modes, incidents, model registry metadata
```
Each module holds its own `routes.php`, `Http/Controllers`, `Models`, `Policies`, `Events`, `database/migrations`.
`config/modules.php` lists enabled modules.
