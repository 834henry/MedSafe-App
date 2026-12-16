# Module: `pharmacovigilance` — e-Yellow Form

**Stage 4 · offline · Engine 3 (Stage 6).**
Requirements: FR-PV-001…010. Field set: `docs/clinical/yellow-form-fields.md`.

## Purpose

Turn ADR reporting from a separate chore into a by-product of the medication review. The project
commits to a **≥ 3-fold increase in ADR reports reaching NAFDAC NPC**, and the mechanism is one link:
a category-5 DTP offers a pre-filled Yellow Form.

## Screens

1. **Report list** — drafts, queued, submitted, acknowledged, rejected. Queue state is visible so a
   pharmacist in a riverine site knows what is still waiting for a network.
2. **Report form** — rendered **from the schema**, in sections: patient · suspected medicine(s) ·
   concomitant medicines · reaction · causality · reporter. Pre-filled from the review wherever
   possible. Live completeness score with the missing fields named.
3. **Naranjo panel** — the ten questions. Engine 3 pre-answers what it can derive (dechallenge,
   rechallenge, timing, alternative causes); the pharmacist confirms every answer before a score exists.
4. **Submit** — validates, shows exactly what is missing, then queues.
5. **Acknowledgement** — `npc_liaison` records the NPC reference. This, not submission, is the KPI
   evidence.
6. **Signal dashboard** — PRR/ROR by drug and MedDRA preferred term, for `researcher` and
   `npc_liaison` only, with a minimum case count before any ratio is shown and wording that states a
   signal is not causation.

## Pre-filling, and its one hard limit

Consuming `DtpRecorded{category: 5}` carries over patient, suspect medicine with dose and dates,
concomitant medicines from the active list, and the DTP description as a starting point.

The limit: **`reaction_text` is the reporter's own words and is never overwritten by the AI.** Engine 3
may propose MedDRA codes alongside it; it may not rewrite it. A regulator reading the report needs the
clinician's description, not a model's paraphrase.

## Offline

Complete and queue reports with no network. The queue survives restart and power loss. Submission
happens when connectivity returns, idempotently — a report must never be submitted twice because a
tablet retried.

## Engine 3

Server-side (FastAPI): the NLP and MedDRA models are too large for a mid-range tablet. The **form
itself is fully offline**; only the AI assistance needs a network, and its absence degrades to manual
entry with a clear message. An unreachable engine must never look like "no codes found".

- **Auto-fill** — draft a report from a review. Every field it fills is an `ai_suggestion` and takes a
  decision.
- **MedDRA coding** — reaction text to candidate LLT/PT codes, with scores and the matched text span.
  Returns candidates; the pharmacist commits one. `meddra_coded_by` records `ai`, `human` or
  `ai_edited`.
- **Naranjo prompts** — derived answers only, all confirmed by a human.
- **Completeness checks** — which required fields are missing and why they matter.

**MedDRA is licensed.** Engine 3 cannot ship before the licence is in place, and MedDRA data is never
committed to the repository.

## Immutability

A report is editable only while `draft`. Once `queued` it is immutable; a correction is a **follow-up
report** with `parent_report_id`. This matches regulatory practice and keeps the record append-only.

## Field set is provisional

Activity A6 commits to agreeing fields with NPC by M7. The form renders from the schema precisely so
that the workshop's outcome is a schema change, not a UI rewrite. Keep the export format in a swappable
adapter: the interim deliverable is an export in the format NPC accepts; direct transmission and
E2B(R3) are future work.

## Done when

- A report can be completed, queued and submitted entirely offline, surviving restart.
- A category-5 DTP produces a pre-filled report in one action.
- Completeness scoring blocks submission when a WHO minimum criterion is absent.
- A submitted report cannot be edited; follow-up reports work.
- The NPC acknowledgement reference is recorded and reportable as KPI evidence.
- The export adapter produces the NPC-agreed format and records a batch ID.
