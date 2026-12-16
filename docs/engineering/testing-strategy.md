# Testing strategy

The project's commitments are testable numbers: sync ≥ 99%, AUROC ≥ 0.80, SUS ≥ 70, task completion
≥ 85%, zero critical vulnerabilities, κ ≥ 0.70, AUROC drop ≤ 0.05. Tests are how those are evidenced,
so the suite is a grant deliverable, not developer hygiene.

## Layers

| Layer | Tool | Covers |
|---|---|---|
| Unit | Vitest · PHPUnit · pytest | Clinical logic: rules, normalisation, unit conversion, search ranking, κ computation, scoring, mode resolution |
| Contract | Generated Zod / Pydantic / Laravel rules | Every payload crossing an app boundary validates against the shared schema |
| Integration | PHPUnit · pytest | API endpoints with the database: permissions, append-only enforcement, audit rows, idempotency |
| Component | Vitest + Testing Library | The AI suggestion pattern, every path including "dismissed without deciding" |
| End-to-end | Playwright | Full clinical workflows, **with the network disabled** |
| Model evaluation | pytest + `ml/evaluation` | Thresholds, calibration, fairness, ONNX parity |
| Performance | Playwright + Lighthouse CI, throttled | Every NFR-PRF target, as a number |
| Security | Dependency scan in CI + independent penetration test | NFR-SEC |
| Usability | Think-aloud sessions, SUS | NFR-USE-001/002 — people, not code |

## The tests that carry the KPIs

### Offline sync — the ≥ 99% figure
The ten scenarios in `docs/architecture/offline-sync-spec.md`, run under fault injection, with the
measured pass rate printed in CI output. Pass rate = operations applied exactly once ÷ operations
queued. A number nobody prints is a number nobody checks.

### Permissions — every row of the matrix
For each row of `docs/requirements/user-roles-and-permissions.md`: one allowed case, one denied case.
The denied case is asserted **at the API**, with a crafted ID, not by checking the UI hid a button.

Specifically required:
- A `researcher` cannot reach an identifier by any route, including a joined list query.
- Annotator A cannot read annotator B's annotation for the same profile.
- A cross-site read by direct ID returns 404.
- A `system_admin` has no clinical read access by default.

### Append-only
For each append-only table: `DELETE` returns 405; a `PATCH` touching a clinical field returns 405;
superseding creates a new row and flips `is_current`.

### De-identification
- A payload containing a name, sent to an AI path, is rejected by FastAPI — not ignored, rejected.
- The stored `input_snapshot` for a suggestion contains no identifier. Assert on the stored value.
- A research export containing an identifier fails the test suite.
- The eCRF cannot store an identifier: there is no field and no API path that accepts one.

### Training-mode exclusion
Insert an `is_training_mode` review with DTPs, then assert it is absent from every KPI query, every
dashboard figure and every export. One shared query scope, one test per consumer.

### Phase attribution
Records either side of a site's `intervention_start_date`, including one created **before** the date and
synced **after** it, must be attributed to the control period. This test protects the entire
stepped-wedge analysis.

### AI governance
- A suggestion shown with no decision writes no clinical record.
- A suggestion is written in `silent` mode with `shown_to_user = false`.
- A model with `passed_thresholds = false` cannot be set `active`, at the API **and** at the database.
- A model without a model card or fairness metrics cannot be `approved`.
- Setting an engine to `off` disables the UI affordance within one sync cycle.
- Engine 2 ranking never suppresses a `major` or `contraindicated` alert.

### Rules
Every rule in `docs/clinical/rules-catalogue.md` gets three tests: fires when it should, does not fire
when it should not, and **does not fire when an input is missing** while recording the gap. The
missing-data test is the one that catches a rule that guesses.

### Model evaluation
In `ml/`, run as part of CI where feasible:
- Thresholds read from `ml/evaluation/thresholds.yaml`, never hard-coded.
- Per-category positive counts reported before any metric.
- Calibration slope and intercept computed, not just discrimination.
- Fairness metrics across all four strata, with denominators.
- Split leakage: patient-ID intersection across splits is empty.
- The two Ekiti sites appear in no training or validation split.
- ONNX parity: Python and ONNX predictions match across the whole test set within a tight tolerance.

### Clinical assistant
The 200-question harness lives in the repository and runs on every corpus, model, prompt or retrieval
change. Reports accuracy and **critical errors separately**. A gate that is not re-run has stopped
being a gate.

## Test data

- **Never real patient data.** Seeded synthetic profiles only, in `apps/api/database/seeders`.
- Seeds cover the awkward cases deliberately: a patient with no creatinine; a dose in a unit that cannot
  be converted; a medicine not in the knowledge base; eleven active medicines; a profile with no DTP;
  a category-5 DTP; a riverine community site; a pharmacist with roles at two sites.
- Knowledge-base fixtures are a small reviewed subset with known severities, so interaction tests do not
  depend on the full content being curated.
- A fixed seed, so a failure is reproducible.

## CI pipeline

On every pull request: lint and type checks · unit tests (three languages) · codegen staleness check ·
cross-module import check · integration tests with MySQL · Playwright offline suite with the sync pass
rate printed · performance budgets on a throttled profile · dependency vulnerability scan.

On main, additionally: the full end-to-end suite, model evaluation where a model exists, and bundle-size
reporting.

A red pipeline blocks merge. Quarantining a flaky clinical test is not an option — fix it or delete it,
because a test nobody trusts is evidence nobody can cite.

## What is not automated

Usability (SUS ≥ 70, task completion ≥ 85%), the penetration test, the DPIA, clinical content review,
and the silent-mode safety comparison. These are scheduled activities with named owners (A9, A10), not
code. Put them in the plan, not in the backlog.
