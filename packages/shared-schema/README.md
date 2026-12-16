# Shared schema

JSON Schema (draft 2020-12) definitions shared by web, API and AI service (ADR-0002).

| Schema | Status |
|---|---|
| `dtp/dtp-taxonomy.json` | Seven categories (Cipolle et al., 2012) — stable. PCNE v9.1 cause codes to be imported from the PCNE document. |
| `dtp/drug-therapy-problem.json` | Draft |
| `ai/ai-suggestion.json`, `ai/pharmacist-decision.json` | Draft |
| `sync/sync-envelope.json` | Draft |
| `pharmacovigilance/yellow-form.json` | **Provisional** — field set must be agreed with NAFDAC NPC (activity A6) |

Run `scripts/codegen.sh` after any change.
