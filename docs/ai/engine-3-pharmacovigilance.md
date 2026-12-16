# Engine 3 — pharmacovigilance AI

**Stage 6 · server-side (FastAPI) · the e-Yellow Form itself stays fully offline.**

Four separable jobs. Build them in this order; each is useful alone.

## 1. Auto-fill from the review

Draft a Yellow Form from a completed review and an ADR-category DTP: patient block, suspect medicine
with dose, route and dates, concomitant medicines from the active list, reaction starting text, timing.

Mostly deterministic mapping, not a model — and that is fine. Most of the reporting burden that stops
pharmacists filing reports is retyping what the system already holds.

**One hard rule: `reaction_text` is the reporter's own words and is never overwritten.** Engine 3 may
propose, annotate and code around it; it may not rewrite it. A regulator needs the clinician's
description.

Every field the engine fills is an `ai_suggestion` and takes an accept / edit / reject decision.

## 2. MedDRA coding of reaction text

Free-text reaction description → candidate MedDRA Lowest Level Terms and Preferred Terms.

- Returns **candidates with scores and the matched text span**, never a committed code.
- The pharmacist commits one; `meddra_coded_by` records `ai`, `human` or `ai_edited`.
- Approach: start with normalised lexical matching against the MedDRA LLT list (plus a synonym layer for
  local terminology and common misspellings); add embedding-based retrieval only if lexical matching
  proves insufficient. A simple, inspectable matcher is easier to defend and easier to correct than a
  fine-tuned model, and MedDRA's own hierarchy does most of the work.
- Multi-term text ("rash and swollen face") must return multiple coded reactions, not one blended guess.
- Evaluate on a pharmacist-coded reference set: top-1 and top-5 accuracy at **PT level** (the level used
  for signal detection), plus the proportion where the correct term appeared among the candidates.

**MedDRA is licensed.** The academic licence is budgeted. Engine 3 cannot ship before it is in place,
and MedDRA data is never committed to the repository — load it from a licensed local source at deploy time.

## 3. Naranjo prompts

Pre-answer the questions derivable from structured data: previous conclusive reports for this reaction
(from the knowledge base), timing of onset relative to therapy start, dechallenge, rechallenge,
alternative causes present among conditions and concomitant medicines, dose-response.

- Leave the rest unanswered. Do not guess to produce a complete-looking form.
- **Every pre-answer is confirmed by the pharmacist** before a score exists. The score is never
  submitted on unconfirmed answers.
- Each pre-answer is an `ai_suggestion` with its own decision.
- The UI states that formal causality assessment remains NAFDAC NPC's function.

## 4. Signal detection (PRR / ROR)

Aggregate disproportionality over submitted reports, into `signal_statistics`.

For each (drug ATC, MedDRA PT) over a window: the 2×2 counts, PRR and ROR with 95% confidence
intervals, and χ².

Guard rails that matter more than the arithmetic:

- **Minimum case count before any ratio is displayed.** With three cases a PRR means nothing, and a
  dashboard showing it will generate false alarms that damage trust in the whole system.
- Computed server-side on a schedule. Never client-side, never patient-level.
- Visible only to `researcher` and `npc_liaison`.
- Wording states plainly that this is **a signal for investigation, not evidence of causation**. The
  national centre decides what a signal means, not this platform.
- Expect this to be underpowered within one project at ten sites. Report it as a capability
  demonstrated and a pipeline ready for national scale, not as a source of findings.

## Availability

Server-side, so it needs a network — but the **form does not**. When Engine 3 is unreachable:

- the form works fully, manually;
- the UI says the AI assistance is unavailable;
- **an unreachable engine never looks like "no codes found"** or a complete form. An empty result
  presented as a finding is the failure mode to design against.

## Governance

Every output goes through `ai_suggestion` / `pharmacist_decision` like every other engine. Mode is
per site. MedDRA coding accuracy, auto-fill acceptance rate and the proportion of Naranjo pre-answers
edited are all monitored — a high edit rate on pre-answers is a signal the derivation logic is wrong,
and is more useful than an aggregate accuracy figure.
