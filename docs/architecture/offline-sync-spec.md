# Offline sync specification

Implements ADR-0003. The KPI is an **offline sync pass rate ≥ 99%**, so this is a tested protocol,
not a best-effort background job. The governing assumption: a pharmacist in a riverine site completes
a full review with no network, on a tablet that may lose power mid-sentence, and nothing is lost.

## Principles

1. **The device is authoritative for writes until the server accepts them.** A write succeeds locally
   first, then replicates. The UI never blocks on the network.
2. **Clinical history is append-only.** Corrections supersede; nothing is overwritten.
3. **Sync is idempotent and resumable.** The same batch may be delivered twice. It must land once.
4. **The user is told the truth.** Pending counts are visible; "saved" never means "synced".

## Device storage (IndexedDB via Dexie)

| Store | Holds |
|---|---|
| `patients`, `medications`, `reviews`, `dtps`, `notes`, `alerts`, `adr_reports`, `messages`, `follow_ups` | Mirrored clinical records for this site |
| `outbox` | Pending writes, FIFO by `queued_at` |
| `kb` | Knowledge-base snapshot + its version |
| `models` | ONNX artefacts + versions |
| `meta` | `sync_cursor`, `last_sync_at`, `device_id`, `schema_version`, session state |
| `suggestions`, `decisions` | AI records made on-device, queued like any other write |

Sensitive fields are encrypted at rest in IndexedDB with a key derived from the session + device PIN.
The store is cleared on logout from a shared tablet and on a server wipe instruction.

## Outbox entry

```json
{
  "op_id": "ULID",
  "entity_type": "drug_therapy_problem",
  "entity_id": "ULID",
  "operation": "create | update | supersede",
  "payload": { },
  "base_revision": 3,
  "schema_version": "0.1.0",
  "queued_at": "2026-01-01T09:00:00Z",
  "attempts": 0,
  "last_error": null,
  "status": "pending | in_flight | acked | conflict | rejected"
}
```

`op_id` is the idempotency key. It is generated once, at queue time, and never regenerated on retry —
regenerating it is how duplicates get created.

## The exchange

`POST /sync` with `Idempotency-Key: <batch ULID>`:

```json
{
  "device_id": "...", "schema_version": "0.1.0",
  "cursor": "server-opaque-cursor-or-null",
  "operations": [ /* up to 200 outbox entries, in queue order */ ]
}
```

Response:

```json
{
  "results": [ { "op_id": "...", "status": "applied|duplicate|conflict|rejected",
                 "server_revision": 4, "server_record": {}, "error": {} } ],
  "changes": [ { "entity_type": "...", "record": {}, "revision": 2 } ],
  "next_cursor": "...",
  "has_more": true,
  "server_time": "...",
  "kb_version": "2026.01.0",
  "model_versions": { "dtp": "1.2.0" }
}
```

Order of work on the server, in one transaction per operation:

1. Reject the whole batch with `410` if `schema_version` is below the minimum supported.
2. For each operation, in order: look up `op_id`. Seen before → return the stored result as
   `duplicate`. Not seen → validate against the schema, check site scope and permissions, apply,
   record the result against `op_id`, write the audit row.
3. Collect server changes since `cursor` for the device's sites, page them, return `next_cursor`.

A per-operation failure never aborts the batch. One bad record must not block a whole shift's work.

## Conflict rules

| Field class | Rule |
|---|---|
| Clinical notes, DTPs, AI suggestions, pharmacist decisions, ADR reports, messages, annotations | **Append-only.** No conflict is possible. A concurrent edit becomes a second version with `supersedes_id`. |
| Mutable fields — medication `status`, dose fields, patient observations, follow-up status | **Last writer wins by `server_received_at`.** The losing version is kept in a history table and flagged `needs_review`. |
| `study_code` and other natural keys | First writer wins. A duplicate returns `conflict`; the device prompts the user to merge. |
| Submitted ADR reports | Immutable once `status != draft`. A late edit becomes a follow-up report. |

Nothing silently disappears. Every losing write is retrievable and surfaced to a human.

## Client loop

- **Triggers:** app start, regained connectivity, a 60-second timer while online, explicit "Sync now",
  and before logout on a shared device.
- **Batching:** up to 200 operations or 1 MB, whichever comes first. Metered 4G is the design constraint.
- **Backoff:** 1s, 2s, 4s … capped at 5 minutes, with jitter. After 10 failed attempts the entry is
  marked `needs_attention` and shown to the user — never dropped.
- **Pull loop:** keep calling while `has_more`, persisting `next_cursor` after each page, so a dropped
  connection resumes rather than restarts.
- **Service worker:** app shell precached (Workbox). Navigation falls back to the cached shell.
  API `GET`s are network-first with a cache fallback; **API writes are never cached by the service
  worker** — they go to the outbox, which is the only write path.

## Power loss

Every outbox write and every local record write is one IndexedDB transaction. In-progress form state is
checkpointed to `meta` on each field blur and on `visibilitychange`, so an abrupt shutdown costs at most
the field being typed. On restart the app offers to resume the unfinished review.

## Tests that define the KPI

`apps/web` Playwright suite, run in CI, is the evidence for "sync pass rate ≥ 99%":

1. Full review created offline → syncs intact when online.
2. Two devices create DTPs for the same patient offline → both survive; neither overwrites.
3. Two devices change the same medication `status` → later `server_received_at` wins; loser is in
   history and flagged.
4. Batch delivered twice (same `op_id`s) → exactly one record each.
5. Connection dropped mid-pull → resumes from `next_cursor`, no gap, no repeat.
6. Power loss simulated mid-review (hard reload) → outbox intact, draft resumable.
7. Stale `schema_version` → `410` and an update prompt, with no data loss.
8. 500 queued operations across 3 entity types → all applied, order preserved within an entity.
9. Device marked wiped → local store cleared, unsynced work reported before clearing.
10. Clock skew ±10 minutes on the device → server timestamps decide; no record is mis-ordered.

Pass rate is measured as operations applied exactly once ÷ operations queued, across a seeded
fault-injection run. Report it in CI output so the number is never guessed.
