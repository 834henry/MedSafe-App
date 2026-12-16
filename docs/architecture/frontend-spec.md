# Front-end specification — `apps/web`

React + TypeScript PWA built with Vite. The reference device is a **mid-range Android tablet**
(₦300,000-class, as budgeted), used on a slow or absent connection, sometimes in daylight, sometimes
shared between pharmacists on a shift.

## Stack (fixed)

| Concern | Choice |
|---|---|
| Build | Vite, TypeScript strict |
| Routing | React Router |
| Server state | TanStack Query, with the offline cache as source of truth |
| Local database | Dexie (IndexedDB) |
| Service worker | Workbox |
| Validation | Zod, **generated** from `packages/shared-schema` |
| On-device inference | `onnxruntime-web` in a Web Worker |
| Tests | Vitest (unit), Playwright (end-to-end, including offline) |
| IDs | `ulid` |

No UI framework is mandated. Whatever is chosen must meet the accessibility and touch-target rules below.

## Directory layout

```
apps/web/src/
  modules/
    registry.ts            ← every module registers here (exists already)
    <module>/
      index.ts             ← ModuleDefinition + route export
      routes.tsx
      components/
      hooks/
      db.ts                ← Dexie tables this module owns
      sync.ts              ← outbox mappers for this module
      ai.ts                ← engine calls, if any
      <module>.test.ts
  core/
    auth/ db/ sync/ ai/ kb/ audit/ flags/ offline/
  ui/                      ← shared primitives, including the AI suggestion pattern
  generated/               ← types + Zod from shared-schema. Never hand-edit.
```

A module may import from `core/` and `ui/`. **A module must not import from another module.**
Cross-module behaviour goes through the event bus (ADR-0004): `DtpRecorded` with category 5
(adverse drug reaction) is published by `dtp` and subscribed by `pharmacovigilance`, which offers a
pre-filled Yellow Form. This is what lets a site switch a module off without breaking the rest.

## Module anatomy

Every module exports a `ModuleDefinition` (see `modules/registry.ts`) with `id`, `title`, `stage`,
`offline` and `roles`. The shell renders navigation from the registry, filtered by the user's roles at
the active site **and** by the module's feature flag. A module with its flag off must not appear, and
its routes must 404 — hiding only the nav link is not sufficient.

## Offline behaviour

Anything marked `offline: true` in the registry must complete a full task with the radio off.
Only `analytics` and `assistant` may require a network.

- Writes go to the local store and the outbox, never straight to the network — see
  `docs/architecture/offline-sync-spec.md`.
- Reads come from the local store first. A screen must never show a spinner waiting on the network
  for data that is already local.
- The app shell is precached. A cold start with no network reaches a usable patient list.
- A persistent, honest status indicator: `Online · synced` / `Online · syncing N` /
  `Offline · N pending` / `N items need attention`. "Saved" never implies "synced".
- Forms checkpoint to IndexedDB on field blur and on `visibilitychange`, because the tablet may lose
  power without warning.

## The AI suggestion pattern (build once, in `ui/`)

Every engine's output is presented by the same component, so a pharmacist learns the interaction once
and the decision record is always captured.

Required parts:
1. A clear visual marker that this is an AI suggestion, not an established fact.
2. The suggestion in clinical language.
3. Confidence, as a qualitative band plus the number.
4. The explanation, always expanded far enough to be read without a click.
5. Three actions: **Accept** · **Edit** · **Reject**. Reject opens the closed reason list.
6. A "Report a problem" affordance that files an `ai_incident`.
7. Nothing is written to the clinical record until one of the three is chosen.

Hard rules: no default selection; no auto-accept on timeout; no "accept all"; dismissing the screen
leaves the suggestion undecided rather than rejected. In `silent` mode the component is never rendered,
and in `rules_only` mode the confidence band is replaced by the rule identifier.

## On-device inference

- Models load in a Web Worker; the main thread is never blocked for more than 50 ms.
- Artefacts are cached in IndexedDB and keyed by model version, fetched from the URI in `/bootstrap`.
- Total engine artefacts on device: **≤ 25 MB**. Cold inference < 500 ms, warm < 150 ms.
- If an artefact is missing, corrupt or its version is not `active`, the module falls back to
  `rules_only` and says so. It must not fall back to "no findings".
- Every inference writes an `ai_suggestion` locally, queued for sync like any other record.

## Performance budget

| Metric | Target on the reference tablet |
|---|---|
| First contentful paint, cold, cached shell | < 2 s |
| Time to interactive patient list, offline | < 3 s |
| Main JS bundle, gzipped | < 350 kB; modules lazy-loaded per route |
| Knowledge-base snapshot on device | < 15 MB (931 drugs with all 13 fields plus indexes) |
| Interaction check, 15 medications, local | < 200 ms |
| Memory ceiling | Usable within 2 GB RAM |

Route-level code splitting is mandatory. The annotation module in particular is research-only and must
never ship in a clinical user's initial bundle.

## Accessibility and field conditions

- Touch targets ≥ 44 × 44 px. Pharmacists use these standing, quickly, sometimes with gloves.
- Contrast ≥ 4.5:1 for text; the UI must be legible in daylight.
- Full keyboard operation for desktop hospital workstations.
- Labels in plain clinical English; no invented abbreviations beyond those in `docs/GLOSSARY.md`.
- Every destructive or irreversible action asks once, naming what will happen.
- No colour-only encoding of severity — always a label as well.
- Strings centralised from the start: the proposal lists Pidgin, Yoruba, Hausa, Igbo and Ijaw as
  future patient-facing languages. Do not translate now; do not hard-code English in components.

## Shared-device handling

- Session timeout with a device PIN to resume (NDPA control).
- Explicit "end shift" that clears the session and reports anything unsynced before clearing.
- The active pharmacist's identity is shown on every clinical screen — attribution of a DTP to the
  wrong pharmacist corrupts the primary outcome.
- A server wipe instruction clears IndexedDB on next contact, after reporting unsynced work.

## Medication search

Port PharmRef's ranking (`docs/PHARMREF-RECOVERY.md`): exact name → prefix → fuzzy within a
length-dependent Levenshtein threshold → substring in any clinical field. Implement it as a pure,
unit-tested TypeScript module in `core/kb/`, not inside a component. This behaviour is what the
PharmRef usability study measured; keep it.

## Testing

- Unit (Vitest): normalisation utilities, search ranking, mode resolution, outbox mappers, Zod guards.
- Component: the AI suggestion pattern — every path, including "dismissed without deciding".
- End-to-end (Playwright): the ten offline scenarios in the sync spec, plus one full review per module
  with the network disabled.
- A CI check that fails when a module imports from another module.
