# Non-functional requirements

The field conditions are the specification: erratic mains power, intermittent and metered
connectivity, riverine travel, shared mid-range Android tablets, and a regulated clinical setting.

## Offline and resilience (NFR-OFF)

| ID | Requirement | Verified by |
|---|---|---|
| NFR-OFF-001 | Every module marked `offline: true` completes a full task with the radio off | Playwright offline suite |
| NFR-OFF-002 | Measured sync pass rate ≥ 99% under fault injection | CI-reported rate |
| NFR-OFF-003 | No clinical data loss on abrupt power loss; at most the field being typed | Hard-reload test mid-review |
| NFR-OFF-004 | Sync resumes rather than restarts after a dropped connection | Cursor-resume test |
| NFR-OFF-005 | A knowledge-base update transfers only deltas | Byte count on a version bump |
| NFR-OFF-006 | The app is usable on first launch after install with no network, once seeded | Cold-start offline test |

## Performance (NFR-PRF) — all on the reference tablet (₦300,000-class Android)

| ID | Requirement |
|---|---|
| NFR-PRF-001 | First contentful paint, cold, cached shell: < 2 s |
| NFR-PRF-002 | Interactive patient list, offline: < 3 s |
| NFR-PRF-003 | Main JS bundle gzipped < 350 kB; modules lazy-loaded per route |
| NFR-PRF-004 | Interaction check, 15 medicines, local: < 200 ms |
| NFR-PRF-005 | Rule engine, full profile: < 200 ms |
| NFR-PRF-006 | On-device inference: < 500 ms cold, < 150 ms warm; never blocking the main thread over 50 ms |
| NFR-PRF-007 | All on-device model artefacts together: ≤ 25 MB |
| NFR-PRF-008 | Knowledge-base device snapshot: < 15 MB |
| NFR-PRF-009 | Usable within 2 GB RAM |
| NFR-PRF-010 | API p95 under 500 ms for interactive reads on the project's hosting |
| NFR-PRF-011 | A sync batch of 200 operations completes within one 30-second connectivity window |

Measure these in CI against a throttled profile, not by impression. A target nobody measures is not a target.

## Power (NFR-PWR)

| ID | Requirement |
|---|---|
| NFR-PWR-001 | No unsaved clinical state held only in memory for longer than one field entry |
| NFR-PWR-002 | A full clinic session on tablet battery without charging; no background polling while idle |
| NFR-PWR-003 | Sync batches are sized so a short connectivity window completes one; partial batches are safe |
| NFR-PWR-004 | On restart after an unexpected shutdown, the app offers to resume the unfinished review |

## Security and privacy (NFR-SEC) — NDPA 2023

| ID | Requirement |
|---|---|
| NFR-SEC-001 | TLS for all transport; HSTS; no mixed content |
| NFR-SEC-002 | AES-256 at rest for the database and for sensitive fields in IndexedDB |
| NFR-SEC-003 | Direct identifiers in one table, separately keyed, reachable only by a restricted audited endpoint |
| NFR-SEC-004 | `apps/ai` never receives a direct identifier — asserted by a test, not by convention |
| NFR-SEC-005 | Role-based access control enforced server-side; the client is never the authority |
| NFR-SEC-006 | Append-only audit log of every read of identifiable data and every write |
| NFR-SEC-007 | Session timeout plus device PIN on shared devices; remote wipe available |
| NFR-SEC-008 | Secrets only in environment variables; no credential, key or token in the repository |
| NFR-SEC-009 | Zero critical vulnerabilities at the independent penetration test (A10 gate) |
| NFR-SEC-010 | A DPIA is completed and kept in `docs/governance/` before rollout |
| NFR-SEC-011 | Dependency vulnerability scanning in CI; a critical advisory blocks release |
| NFR-SEC-012 | Rate limiting on auth and on the identifier endpoint; lockout after repeated failures |
| NFR-SEC-013 | No patient data in logs, error reports or analytics payloads |
| NFR-SEC-014 | Backups encrypted, daily, restore-tested at least once before rollout |

## Data quality and integrity (NFR-DAT)

| ID | Requirement |
|---|---|
| NFR-DAT-001 | Clinical records are append-only; no path deletes or overwrites one |
| NFR-DAT-002 | All primary keys are client-generatable ULIDs |
| NFR-DAT-003 | Every write is idempotent by `op_id` |
| NFR-DAT-004 | `is_training_mode` rows are excluded from every KPI query, dashboard and export |
| NFR-DAT-005 | `source` on a DTP and `shown_to_user` on a suggestion are never defaulted |
| NFR-DAT-006 | Data shapes crossing an app boundary are generated from `packages/shared-schema` |
| NFR-DAT-007 | Knowledge-base content is imported from versioned files, never hand-edited in the database |
| NFR-DAT-008 | Timestamps stored UTC with millisecond precision; display in Africa/Lagos |
| NFR-DAT-009 | Clock skew on a device never reorders records; server receipt time decides |

## Usability and accessibility (NFR-USE)

| ID | Requirement |
|---|---|
| NFR-USE-001 | Mean SUS ≥ 70 at usability round 2 |
| NFR-USE-002 | Task completion ≥ 85% in usability testing |
| NFR-USE-003 | Touch targets ≥ 44 × 44 px |
| NFR-USE-004 | Text contrast ≥ 4.5:1; legible in daylight |
| NFR-USE-005 | Full keyboard operation on desktop workstations |
| NFR-USE-006 | Severity never encoded by colour alone |
| NFR-USE-007 | All user-facing strings centralised and translatable; no hard-coded English in components |
| NFR-USE-008 | Alert burden per review is reported and does not rise between releases without a recorded reason |
| NFR-USE-009 | The active pharmacist's identity is visible on every clinical screen |

## Maintainability (NFR-MNT)

| ID | Requirement |
|---|---|
| NFR-MNT-001 | A module does not import from another module; enforced by a CI check |
| NFR-MNT-002 | Each clinical module has the same name in web, API and AI service |
| NFR-MNT-003 | A schema change regenerates types in all three apps in one command |
| NFR-MNT-004 | TypeScript strict; static analysis on PHP and Python; lint and tests green on every PR |
| NFR-MNT-005 | Every significant decision is an ADR; an accepted ADR is superseded, never edited |
| NFR-MNT-006 | A new team member reaches a running stack from a clean machine by following one document |
| NFR-MNT-007 | No generated file is hand-edited; `generated/` is reproducible from source |

## Deployability and operations (NFR-OPS)

| ID | Requirement |
|---|---|
| NFR-OPS-001 | `docker compose up` brings up the whole stack locally |
| NFR-OPS-002 | Database changes are forward-only migrations, runnable on a live system |
| NFR-OPS-003 | A model rollback needs no rebuild or redeploy |
| NFR-OPS-004 | An engine kill switch takes effect at every site within minutes |
| NFR-OPS-005 | Health endpoints for API, AI service and database; a failing AI service degrades the UI rather than breaking it |
| NFR-OPS-006 | Deployment is documented well enough for a site to be onboarded without the platform lead present |

## Regulatory and reporting (NFR-REG)

| ID | Requirement |
|---|---|
| NFR-REG-001 | Model development and reporting follow TRIPOD+AI; any prediction is reproducible from `inputs_hash` and `input_snapshot` |
| NFR-REG-002 | Early clinical evaluation follows DECIDE-AI |
| NFR-REG-003 | Trial reporting follows the CONSORT extension for stepped-wedge designs |
| NFR-REG-004 | Every engine has a published model card before activation |
| NFR-REG-005 | Fairness reported by setting, locality, sex and age band at every evaluation |
| NFR-REG-006 | Research data retained 5 years; de-identified sharing under a data-use agreement |
| NFR-REG-007 | MedDRA is licensed before Engine 3 release; MedDRA data is never vendored into the repository |

## Explicitly out of scope now (NFR-OOS)

Designed for, not built in this grant (proposal §"Future features"):
direct API submission to NAFDAC NPC and E2B(R3) ICSR export; a FHIR R4 interface; NHIA reimbursement
reporting; patient-facing languages beyond English; multi-state or national tenancy.

Do not build these. Do not block them either — naming and interfaces keep them cheap to add later.
