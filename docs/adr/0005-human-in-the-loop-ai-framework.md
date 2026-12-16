# ADR-0005: Human-in-the-loop AI framework before any model

**Status:** Accepted

## Context
The proposal requires explainability, pharmacist decisions on every suggestion, silent-mode testing, per-category rules-only fallback, incident review and drift monitoring.

## Decision
All engines produce a common `ai_suggestion` record (engine, model version, inputs hash, output, confidence, explanation). Every suggestion shown to a user requires a `pharmacist_decision` (accept / edit / reject + reason). Each engine runs in one of four modes per site: `off`, `silent` (logged, not shown), `active`, `rules_only`. Modes can be set per DTP category.

## Consequences
Silent-mode testing, acceptance/override KPIs, real-world PPV and the feedback loop come for free. Any engine can be suspended within minutes after a critical incident.
