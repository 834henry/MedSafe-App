# API contract — `/api/v1`

Laravel REST API. JSON in, JSON out. Bearer tokens (Sanctum). All times ISO-8601 UTC.
Request bodies and responses are validated against `packages/shared-schema` — generate the Laravel
validation rules with `make codegen`; never hand-write a rule that duplicates a schema.

## Conventions

| Topic | Rule |
|---|---|
| Versioning | Path-versioned. A breaking change creates `/api/v2`; `/api/v1` keeps working until every device has updated. |
| Auth | `Authorization: Bearer <token>`. `X-Device-Id` and `X-Schema-Version` required on every call from the PWA. |
| Idempotency | Any write accepts `Idempotency-Key`. The sync endpoint requires it. Replaying a key returns the original result, never a duplicate record. |
| IDs | Clients send the ULID they generated. The server does not mint IDs for client-creatable records. |
| Errors | `{ "error": { "code": "...", "message": "...", "details": {...} } }` with a stable machine code. Never leak a stack trace or SQL. |
| Paging | Cursor-based: `?cursor=&limit=` → `{ "data": [...], "next_cursor": "..." }`. Offsets break under concurrent writes. |
| Scoping | Every query is filtered by the caller's site memberships server-side. A client-supplied `site_id` is validated against them, never trusted. |
| Rate limits | Per user and per device. Sync endpoints get a higher ceiling than interactive ones. |
| Audit | Reads of identifiable data and all writes emit an `audit_log` row inside the request transaction. |

HTTP codes: `200` read, `201` created, `202` accepted (queued for NPC), `204` no content,
`400` malformed, `401` unauthenticated, `403` forbidden, `404` not found (also used instead of `403`
when revealing existence would leak data), `409` conflict (revision mismatch), `410` gone (schema
version too old — client must update), `422` validation failed, `429` rate limited, `503` AI service down.

---

## Auth and bootstrap

| Method | Path | Notes |
|---|---|---|
| `POST` | `/auth/login` | email + password (+ MFA code when enrolled). Returns token, user, roles per site, and the sites the user may act in. |
| `POST` | `/auth/logout` | Revokes the current token. |
| `POST` | `/auth/refresh` | — |
| `POST` | `/auth/change-password` | — |
| `GET` | `/me` | User, roles, sites, resolved feature flags. The PWA caches this for offline role checks. |
| `POST` | `/devices/register` | Registers a device to a site; returns `device_id`. |
| `POST` | `/devices/{id}/wipe` | `site_admin` / `system_admin`. Sets `is_wiped`; the device clears IndexedDB on next contact. |
| `GET` | `/bootstrap` | One call the PWA makes after login: feature flags, role matrix, current `kb_version`, active model versions and their ONNX URIs, site trial phase. Keeps first paint to a single round trip on a 4G tether. |

## Sync — the one endpoint that must never lose data

| Method | Path | Notes |
|---|---|---|
| `POST` | `/sync` | Bidirectional batch. Contract: `packages/shared-schema/schemas/sync/sync-envelope.json`. Full protocol: `docs/architecture/offline-sync-spec.md`. |
| `GET` | `/sync/status` | Server time, current schema version, minimum supported client version. |

## Patients and clinical data

| Method | Path | Notes |
|---|---|---|
| `GET` | `/patients` | Site-scoped, pseudonymous fields only. Search by `study_code`. |
| `POST` | `/patients` | Client-generated ULID + `study_code`. |
| `GET` | `/patients/{id}` | Pseudonymous record, conditions, allergies, active medications. |
| `PATCH` | `/patients/{id}` | Clinical observations (weight, creatinine). |
| `GET` | `/patients/{id}/identifiers` | **Restricted.** `pharmacist`/`site_admin` at that site only. Always audited. Rate-limited hard. Never returned inside a list response. |
| `PUT` | `/patients/{id}/identifiers` | Same restriction. |
| `GET` · `POST` | `/patients/{id}/conditions` | — |
| `GET` · `POST` | `/patients/{id}/allergies` | — |
| `GET` · `POST` · `PATCH` | `/patients/{id}/medications` | `PATCH` may change `status`, dose fields and adherence; mutable per ADR-0003. |
| `POST` | `/patients/{id}/medications/reconcile` | Takes two medication lists, returns the differences for the pharmacist to resolve. |
| `GET` | `/patients/{id}/pmr` | Personal medication record, printable/patient-facing shape. |

## Review, DTPs, interactions

| Method | Path | Notes |
|---|---|---|
| `GET` · `POST` | `/reviews` | `POST` opens a review. |
| `GET` | `/reviews/{id}` | Review with medications, DTPs, alerts, notes. |
| `PATCH` | `/reviews/{id}` | Workup step completion; `completed_at`. Rejects completion while a workup step is unticked. |
| `POST` | `/reviews/{id}/notes` | Append-only. |
| `GET` · `POST` | `/reviews/{id}/dtps` | — |
| `POST` | `/dtps/{id}/supersede` | The only way to "edit" a DTP. Body is the corrected record. |
| `POST` | `/dtps/{id}/prescriber-response` | `prescriber` role. Accept / decline an intervention. |
| `POST` | `/dtps/{id}/outcome` | Resolution outcome. |
| `POST` | `/reviews/{id}/interactions/check` | Server-side check. The device normally runs this locally; this is the online/verification path. Returns alerts with KB severity and, when Engine 2 is `active`, ranked order. |
| `POST` | `/interaction-alerts/{id}/action` | Records `action_taken`. This is the "interactions acted on" outcome — no action recorded means no credit. |

## Pharmacovigilance

| Method | Path | Notes |
|---|---|---|
| `GET` · `POST` | `/adr-reports` | `POST` may carry `dtp_id` to pre-fill from an ADR-category DTP. |
| `GET` · `PATCH` | `/adr-reports/{id}` | `PATCH` only while `status = draft`. |
| `POST` | `/adr-reports/{id}/validate` | Returns `completeness_score` and `missing_required_fields` without submitting. |
| `POST` | `/adr-reports/{id}/submit` | `202`. Validates required fields, sets `queued`, enqueues for NPC. |
| `POST` | `/adr-reports/{id}/acknowledge` | `npc_liaison`. Records the NPC reference — the KPI evidence. |
| `POST` | `/adr-reports/export` | Batch export in the NPC-agreed format. Returns an `export_batch_id`. |
| `GET` | `/pharmacovigilance/signals` | PRR/ROR table. Aggregate only; requires `researcher` or `npc_liaison`. |

## Communication and follow-up

| Method | Path | Notes |
|---|---|---|
| `GET` · `POST` | `/messages` | Threaded. Participants are checked against patient site scope. |
| `POST` | `/messages/{id}/read` | — |
| `GET` · `POST` | `/referrals` · `PATCH /referrals/{id}` | — |
| `GET` · `POST` | `/follow-ups` · `PATCH /follow-ups/{id}` | `GET` default sort is `priority_score` desc. |

## AI

The PWA talks to the Laravel API, never to FastAPI directly. Laravel pseudonymises, forwards, and
stores the suggestion. This boundary is what keeps identifiers out of `apps/ai`.

| Method | Path | Notes |
|---|---|---|
| `POST` | `/ai/dtp/suggest` | Server-side Engine 1 (fallback when on-device inference is unavailable). Returns an `ai_suggestion`. |
| `POST` | `/ai/interactions/rank` | Engine 2. |
| `POST` | `/ai/pharmacovigilance/autofill` | Engine 3: draft Yellow Form from a review. |
| `POST` | `/ai/pharmacovigilance/code-reaction` | Engine 3: reaction text → MedDRA candidates with confidence. Returns candidates, never a committed code. |
| `POST` | `/ai/assistant/ask` | Engine 4. Online only. Returns answer + citations, or a refusal. Never called when `engine.assistant.mode != active`. |
| `GET` | `/ai/suggestions/{id}` | Includes the explanation payload. |
| `POST` | `/ai/suggestions/{id}/decision` | **Required** for any suggestion with `shown_to_user = true`. Body: accept / edit / reject + reason. |
| `POST` | `/ai/incidents` | Any user can raise one. Starts the 72-hour clock. |
| `GET` · `PATCH` | `/ai/incidents` · `/ai/incidents/{id}` | Review and outcome. |
| `GET` | `/ai/models` | Registry: versions, metrics, status, ONNX URIs. |
| `POST` | `/ai/models/{id}/status` | `system_admin` + sign-off. Rejects `active` when `passed_thresholds = false`. |
| `GET` | `/ai/drift` | Drift and real-world performance per engine and site. |

### Internal — Laravel → FastAPI (not public)
`POST /internal/engines/{engine}/infer` · `GET /internal/models` · `GET /internal/health`.
Service-token auth on a private network. Payloads are pseudonymous by construction: a request carrying
a field that looks like an identifier must be rejected by FastAPI, not merely ignored.

## Knowledge base

| Method | Path | Notes |
|---|---|---|
| `GET` | `/kb/version` | Current version and checksum. |
| `GET` | `/kb/bundle?version=` | Full snapshot for a fresh device. |
| `GET` | `/kb/delta?from=` | Changed records only — the normal path on metered 4G. |
| `GET` | `/kb/drugs?q=` | Server-side search; mirrors the device's local search ranking. |
| `GET` | `/kb/drugs/{id}` | All 13 fields. |

## Research and analytics

| Method | Path | Notes |
|---|---|---|
| `GET` · `POST` | `/research/audit-profiles` | Stage 1 eCRF. |
| `POST` | `/research/audit-profiles/{id}/assign` | Allocates two blinded annotators. |
| `GET` · `POST` | `/research/annotations` | A `GET` by one annotator never returns the other's annotation for the same profile. |
| `GET` · `POST` | `/research/adjudications` | `adjudicator` only; sees both. |
| `GET` | `/research/agreement` | Cohen's κ per category, with CIs. |
| `POST` | `/research/dataset/split` | Site-stratified 70/15/15; stable and idempotent. |
| `POST` | `/research/exports` | De-identified export job. `researcher` only. Excludes `is_training_mode` rows. Always audited. |
| `GET` | `/analytics/dashboard` | Site/state indicators. |
| `GET` | `/analytics/kpis` | The A1–A16 KPI scorecard — see `docs/engineering/kpi-instrumentation.md`. |

## Administration

| Method | Path | Notes |
|---|---|---|
| `GET` · `POST` · `PATCH` | `/admin/sites` | Includes `intervention_start_date` and `trial_arm_sequence`. |
| `GET` · `POST` · `PATCH` | `/admin/users` · `/admin/users/{id}/roles` | — |
| `GET` · `PUT` | `/admin/feature-flags` | Site-scoped overrides. Every change is audited with before/after. |
| `GET` | `/admin/audit-log` | Filterable. `system_admin` and site-scoped `site_admin`. |

## Things this API must refuse

Write these as tests, not comments:

1. `DELETE` on any append-only resource → `405`.
2. `PATCH` touching a clinical field on an append-only resource → `405` with a pointer to `/supersede`.
3. Any response body containing a name, hospital number or phone outside `/patients/{id}/identifiers`.
4. Any request to `/ai/*` whose payload still carries an identifier.
5. Setting a model `active` when `passed_thresholds = false`.
6. Returning an `ai_suggestion` with `shown_to_user = true` and `mode = silent`.
7. A cross-site read, including by ID guessing.
8. A client whose `X-Schema-Version` is below the supported minimum → `410`, forcing an update.
