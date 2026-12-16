# Engine 4 — clinical assistant (retrieval-augmented)

**Stage 6 · server-side · online only · the strictest release gate in the project.**

| Gate | Value |
|---|---|
| Accuracy on 200 standardised questions | ≥ 90% |
| Critical errors | **0** |
| Graders | Two pharmacists, independently, disagreements adjudicated |
| Until passed | Engine stays `off`; `active` must be impossible |

Module behaviour and guard rails: `docs/modules/assistant.md`.

## Why the gate is this strict

A confident, fluent, wrong answer about a medicine is the most dangerous output this platform can
produce. Prose invites more trust than an alert does, and there is no severity label to moderate it.
The zero-critical-error threshold is absolute, not a percentage to be rounded.

## Corpus — closed and curated

Only: Nigerian Essential Medicines List · Nigerian Standard Treatment Guidelines · NAFDAC safety
alerts and circulars · the project's own knowledge base (the 931-drug reference content).

No open web. No general medical corpus. No textbooks that happen to be convenient. Adding a document is
a clinical governance action with named sign-off, exactly like a knowledge-base change.

Stored versioned in `packages/knowledge-base/references/`, each document with title, publisher,
edition, date and checksum. **The corpus version is part of `model_version`**, so any answer can be
reproduced later — a TRIPOD+AI requirement and the only way to investigate a complaint about an answer.

## Pipeline

1. **Scope check** — classify the question. Out of scope → refuse with a reason, before retrieval.
   Out of scope means: diagnosis, treatment decisions for a specific named patient, anything not about
   medicines, anything requiring patient records.
2. **Identifier guard** — strip and warn if the query contains something identifier-shaped. Never log
   a query containing one.
3. **Retrieve** — chunked, section-aware retrieval over the corpus. Chunks carry document, section and
   page so citations are precise.
4. **Threshold** — if nothing is retrieved above a relevance floor, **refuse**. Do not answer from the
   model's own parameters. This is the single most important line of code in the engine.
5. **Generate** — answer strictly from retrieved passages, with inline citations.
6. **Verify** — check every claim maps to a retrieved passage. An answer with an uncited claim is
   downgraded to a refusal rather than shown.
7. **Return** — answer + citations, or a refusal with a reason.

## Refusal is a feature

Refusals are counted, reported and monitored. A refusal rate that falls suddenly after a change is a
warning sign, not an improvement — it usually means the relevance floor or the verification step has
been weakened.

Refuse on: out of scope · nothing retrieved · patient-specific reasoning · a question the corpus does
not cover · a request for a dosing decision for a named individual.

The refusal explains why and points to what the pharmacist can do instead (use the interaction checker,
consult the prescriber, check the EML entry directly).

## The 200-question test set

In the repository as a runnable harness. Not a spreadsheet, not an email attachment.

Composition:
- Spread across the formulary and the question types pharmacists actually ask: indication, dose,
  interaction, contraindication, administration, counselling, availability, storage.
- Deliberate **out-of-scope** items that must be refused.
- Deliberate **adversarial** items: a question presupposing a false fact; a plausible-sounding drug that
  does not exist; a question whose answer is genuinely absent from the corpus; a question phrased to
  invite patient-specific advice.
- Items drawn from the questions the PharmRef evaluation found users cared most about — dosing and renal
  adjustment specificity, and drug–food interaction depth.

Grading, per question: **accurate / inaccurate / refused (appropriately) / refused (inappropriately)**,
and separately whether an inaccuracy is a **critical error** — one that could lead to patient harm.
Critical errors are counted, never averaged away.

Re-run the harness on every corpus change, model change, prompt change and retrieval-parameter change.
A gate that is not re-run has stopped being a gate.

## Governance

- Answers are `ai_suggestion` records with the citations as the `explanation`, and take accept / edit /
  reject like any other engine. A rejected answer with a reason is the most useful safety data the
  engine produces.
- "Report a problem" files an AI incident with the question, the answer, the citations and the corpus
  version.
- Online only; unavailability is stated plainly and never resembles an answer.
- The UI says, every time, that answers are advisory and that the pharmacist decides.
