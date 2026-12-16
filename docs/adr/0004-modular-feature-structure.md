# ADR-0004: Feature modules mirrored across apps

**Status:** Accepted

## Context
The platform must grow (new modules, new AI engines, national scale-up) without rewrites.

## Decision
Each clinical capability is a module with the same name in every layer: schema, `apps/api/app/Modules/<Module>`, `apps/web/src/modules/<module>`, `apps/ai/app/engines/<engine>`. Modules register themselves and are switched on per site by feature flags. Modules talk to each other through events (e.g. `DtpRecorded` with category ADR → offers a Yellow Form), not direct imports.

## Consequences
Features can be added, piloted at one site, or turned off without touching others.
