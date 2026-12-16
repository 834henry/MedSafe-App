# Architecture overview

```
                    ┌──────────────────────────── Device (tablet / PC) ───────────────────────────┐
                    │  React PWA                                                                   │
  Pharmacist ─────▶ │   modules/ (cmr, dtp, interactions, pharmacovigilance, messaging, ...)       │
                    │   IndexedDB (Dexie)  ◀──▶  Outbox / sync engine                              │
                    │   ONNX Runtime Web: Engine 1 (DTP), Engine 2 (interaction ranking)           │
                    │   Knowledge base snapshot (drugs, interactions, rules)                       │
                    │   Service worker (app shell, offline)                                        │
                    └──────────────────────────────┬───────────────────────────────────────────────┘
                                                   │ HTTPS (TLS) — sync when online
                    ┌──────────────────────────────▼───────────────────────────────────────────────┐
                    │  Laravel API  (/api/v1)                                                      │
                    │   Auth, RBAC, sites, feature flags · sync endpoint · audit log               │
                    │   app/Modules/<Module> · research exports · NPC export                        │
                    │   MySQL 8 (system of record, AES-256 at rest)                                │
                    └──────────────────────────────┬───────────────────────────────────────────────┘
                                                   │ internal network, service token
                    ┌──────────────────────────────▼───────────────────────────────────────────────┐
                    │  FastAPI AI service                                                          │
                    │   engines/ (dtp, interactions, pharmacovigilance, assistant)                 │
                    │   model registry · training pipelines (GPU workstation) · RAG index           │
                    └──────────────────────────────────────────────────────────────────────────────┘
```

## Responsibilities

| Component | Owns | Does not own |
|---|---|---|
| **Web (PWA)** | UI, offline storage, on-device inference (Engines 1–2), knowledge-base snapshot | Final record of truth |
| **API (Laravel)** | Identity, permissions, record of truth, sync and conflict resolution, audit, exports | Model training |
| **AI service (FastAPI)** | Training, evaluation, model packaging, server-side inference (Engines 3–4), drift metrics | Patient identity (receives pseudonymised data only) |

## Why this split
- The proposal specifies React + Laravel + MySQL + FastAPI; this keeps to it so the plan and budget stay aligned.
- On-device models mean Engines 1 and 2 work in riverine sites with no network.
- Engine 4 (assistant) needs large retrieval indexes and is online-only by design.
- The AI service never sees names or hospital numbers; the API sends pseudonymous IDs.

## Key cross-cutting designs
- **Offline sync** — ADR-0003
- **Shared schemas and code generation** — ADR-0002
- **Modular feature structure** — ADR-0004
- **Human-in-the-loop AI framework** — ADR-0005
- **Terminology and interoperability** — ADR-0006
- **Security and privacy** — `security.md`
