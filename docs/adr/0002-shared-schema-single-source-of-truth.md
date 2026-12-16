# ADR-0002: Shared schemas as the single source of truth

**Status:** Accepted

## Context
Three languages (TypeScript, PHP, Python) and offline clients that may run old versions all need the same data shapes. Hand-copied types drift.

## Decision
Data contracts are JSON Schema (draft 2020-12) files in `packages/shared-schema/schemas`. Types are generated: TypeScript via `json-schema-to-typescript`, Python via `datamodel-code-generator` (Pydantic), PHP via validation rules. Every schema carries a `version`.

## Consequences
One change updates all apps. Old offline clients are detected by schema version during sync and asked to update.
