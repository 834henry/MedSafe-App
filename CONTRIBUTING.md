# Contributing

## Branches and commits
- `main` is always deployable. Work on `feature/<stage>-<short-name>`, e.g. `feature/s2-cmr-workup`.
- Conventional commits: `feat(dtp): ...`, `fix(sync): ...`, `docs(adr): ...`, `chore(ci): ...`.
- Every pull request: passing CI, one reviewer, and an updated doc or ADR if behaviour changes.

## Adding a new feature module
A module has the **same name in every app** so it is easy to find:

| Layer | Location |
|---|---|
| Contract | `packages/shared-schema/schemas/<module>/` |
| API | `apps/api/app/Modules/<Module>/` (routes, controllers, models, policies, migrations) |
| Web | `apps/web/src/modules/<module>/` (pages, components, offline store, hooks) |
| AI (if any) | `apps/ai/app/engines/<engine>/` |
| Docs | `docs/requirements/modules/<module>.md` |

Register the module in `apps/api/config/modules.php` and `apps/web/src/modules/registry.ts`,
and give it a feature flag so it can be enabled per site.

## Changing a data contract
1. Edit the JSON Schema in `packages/shared-schema`.
2. Run `scripts/codegen.sh` to regenerate TypeScript, PHP and Python types.
3. Bump the schema version if the change is not backward compatible (old offline clients must still sync).

## Clinical content
Changes to `packages/knowledge-base` need sign-off from a clinical pharmacist on the team,
recorded in the file's `CHANGELOG.md`.

## Never commit
Patient-derived data, credentials, or trained model files. The `.gitignore` blocks the usual paths;
check `git status` before every commit.
