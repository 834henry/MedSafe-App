# Definition of done, and coding standards

## A change is done when

1. It satisfies the FR or NFR it claims, by the acceptance criteria written in
   `docs/requirements/`, and the IDs are in the commit message.
2. Data shapes it touches come from `packages/shared-schema` via `make codegen`. No hand-copied type.
3. It has tests at the right level (`testing-strategy.md`), including the negative case. A permission
   change is tested at the API, not the UI.
4. Lint, type checks and the full test suite pass. TypeScript strict, no new `any`.
5. If it touches a module marked `offline: true`, it works with the network disabled, and there is a
   test that proves it.
6. If it touches a clinical record, the record is still append-only and still carries `site_id`,
   `created_by` and `recorded_at`.
7. If it touches identifiable data, the audit row is written inside the same transaction.
8. If it adds or changes an AI path, a suggestion is recorded in every mode and a decision is required
   before any clinical write.
9. If it changes clinical content, a named clinical pharmacist has signed off and `CHANGELOG.md` records it.
10. Documentation that is now wrong has been updated in the same commit. A stale spec is worse than none,
    because the next session will trust it.
11. `docs/requirements/traceability.md` is updated if a proposal commitment is now met.
12. Nothing secret, nothing real, nothing patient-derived has been committed.

## A stage is done when

Its exit criterion in `docs/ROADMAP.md` is met **and demonstrated**, not asserted. For Stage 2 that
means someone completes a review on an actual tablet in airplane mode and watches it sync.

Also, before leaving a stage: the traceability table is current, the KPI instrumentation for anything
that stage measures is in place, and performance targets touched by that stage are measured with numbers
in CI output.

## Commits and branches

- Conventional commits: `feat(dtp): …`, `fix(sync): …`, `docs(ai): …`, `test(interactions): …`,
  `chore(ci): …`. Scope is the module or app.
- Reference FR IDs: `feat(pv): completeness scoring on the Yellow Form (FR-PV-004)`.
- Branches: `feature/<stage>-<short-name>`, e.g. `feature/3-interaction-classes`.
- One concern per pull request. A PR nobody can read is a PR nobody reviewed.
- Never commit: `.env`, credentials, API keys, trained model binaries, real patient data, MedDRA data,
  anything under `ml/data/`.

## Code standards

### All languages
- Names say what the thing is in clinical terms. `dailyDoseMg`, not `dd`. `prescriberResponse`, not `pr`.
- No magic numbers in clinical logic. A threshold comes from `ml/evaluation/thresholds.yaml` or the
  knowledge base, never from a literal in a function.
- Fail closed. Missing input means no finding and a recorded gap, never an assumed value.
- One place for each piece of logic. Unit conversion, mode resolution, phase attribution and the
  training-mode exclusion each exist exactly once.
- Comments explain *why*. The clinical reason a rule exists is worth a sentence; the mechanics are not.

### TypeScript (`apps/web`)
- Strict mode. No `any`, no non-null assertions on data from the network or the database.
- Validate at the boundary with the generated Zod schemas: API responses, sync payloads, IndexedDB reads.
- Pure functions for clinical logic (rules, scoring, normalisation, search ranking), in `core/`, unit
  tested. Components render; they do not compute dose arithmetic.
- No module-to-module imports. Use the event bus.
- Inference and heavy work in a Web Worker. The main thread is never blocked over 50 ms.

### PHP (`apps/api`)
- Modules under `app/Modules/<Module>`, registered in `config/modules.php`.
- Authorisation in policies, driven by `role_user` with the site in scope. Not in controllers.
- Forward-only migrations, runnable on a live system.
- Every write and every identifiable read emits an audit row in the same transaction.
- Static analysis (PHPStan or Larastan) at a level the team keeps green.

### Python (`apps/ai`)
- Type hints throughout; Pydantic models generated from the shared schemas.
- Feature derivation is **one code path** used at training and inference. A second implementation for
  serving is how a model gets fed features it never saw.
- Experiments are reproducible: seeds fixed, dataset version and git commit recorded in the registry.
- Reject a payload that carries anything identifier-shaped. Do not silently ignore it.
- No notebook is a dependency. Notebooks explore; `ml/pipelines/` runs.

## Things that are defects, not preferences

- A clinical record that can be deleted or overwritten.
- A `source` on a DTP, or `shown_to_user` on a suggestion, set by a default.
- An identifier reaching `apps/ai`, an export, a log or a researcher.
- A KPI query that does not exclude `is_training_mode`.
- Phase attribution derived from sync time instead of `recorded_at`.
- An AI suggestion that writes a clinical record without a decision.
- An alert generated from knowledge-base content with no reviewed severity.
- A findings panel with no coverage note.
- A model set `active` without passing thresholds, or without a model card and fairness metrics.
- An annotator able to read the other annotator's work for the same profile.
- A regenerated file edited by hand.
- A performance target claimed without a measured number.

## Review questions

Ask these of every substantial change:

1. Does it work offline, and is that tested?
2. What happens when the input is missing — does it guess?
3. Can a pharmacist understand what it tells them and judge whether it is right?
4. Does it make the record of what happened more or less complete?
5. Could it leak an identifier by any route, including a join, a log or an error message?
6. Does it make the trial outcome more or less measurable?
7. If it is wrong in production, how quickly can it be turned off?
