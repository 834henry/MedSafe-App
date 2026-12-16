# ADR-0003: Offline-first synchronisation

**Status:** Accepted

## Context
Riverine sites have erratic power and connectivity. Reviews must never be lost, and two devices may edit the same patient.

## Decision
Records get client-generated ULIDs. Every write goes to IndexedDB and an outbox queue. The sync endpoint accepts batches and returns server changes since the last cursor. Conflict rules: clinical notes, DTPs, decisions and ADR reports are **append-only** (never overwritten); mutable fields (e.g. medication status) use last-writer-wins by server-received time, with the losing version kept in history and flagged for review.

## Consequences
No silent data loss. Sync is idempotent and resumable. KPI: offline sync pass rate ≥ 99%, tested with an automated airplane-mode test suite.
