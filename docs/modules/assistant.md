# Module: `assistant` — guard-railed clinical assistant

**Stage 6 · online only · Engine 4.** Requirements: FR-AST-001…005.

## Purpose

Answer medicine-information questions from **curated national references only**: the Nigerian Essential
Medicines List, Standard Treatment Guidelines, NAFDAC alerts and the project's own knowledge base.

This is the module with the most capacity to do harm, because a confident wrong answer about a medicine
is dangerous and a pharmacist is more likely to trust prose than an alert. The release gate reflects
that: **≥ 90% accuracy and zero critical errors on 200 graded questions**, judged independently by two
pharmacists, before any user sees it.

## Screens

1. **Ask** — a question box with a clear statement of scope: medicine information, from national
   references, not patient-specific advice.
2. **Answer** — the answer, then its citations, each naming the document and section and linking to the
   retrieved passage. An answer with no citation is shown as a refusal, not as an answer.
3. **Refusal** — a plain explanation of why the question is out of scope and what to do instead.
4. **Feedback** — accept / edit / reject with a reason, like every other engine, plus a "Report a
   problem" action that files an AI incident.
5. **Offline state** — "The assistant needs a connection." Never an empty answer.

## Guard rails

| Rule | Why |
|---|---|
| Retrieval over a closed, curated corpus only | No open web, no general medical corpus. The proposal says curated national references. |
| Every claim traceable to a retrieved passage | Without a citation there is nothing for a pharmacist to check |
| No retrieved context → refuse | Better an honest nothing than a plausible paragraph |
| Refuse out of scope | Diagnosis, individual treatment decisions, dosing for a specific named patient, anything not about medicines |
| Never patient-specific | The assistant does not receive patient records. Patient-specific reasoning is Engines 1 and 2, with explanations and a decision step |
| No identifiers in a query | Strip and warn; never log a query containing one |
| Online only | Declared in the proposal; the retrieval index cannot sit on a tablet |
| Answers are advisory | Stated in the UI, every time |

## Corpus

Versioned alongside the knowledge base: `packages/knowledge-base/references/`. Each document records
title, publisher, edition, date and a checksum. The corpus version is part of the engine's
`model_version`, so an answer can be reproduced later — a TRIPOD+AI requirement.

Adding a document is a clinical governance action with sign-off, exactly like a knowledge-base change.
Do not add convenience sources.

## The 200-question test set

Lives in the repository as a harness, not a spreadsheet in someone's email.

- Questions span the formulary and the question types pharmacists actually ask (indication, dose,
  interaction, contraindication, counselling, availability), plus deliberate out-of-scope and
  adversarial items that should be refused.
- Two pharmacists grade independently; disagreements adjudicated.
- Grading records accuracy and, separately, **critical errors**: an answer that could lead to patient
  harm. The threshold for critical errors is zero, not a percentage.
- The harness is re-run on every corpus or model change. Shipping a change without re-running it is how
  a gate quietly stops being a gate.

## Done when

- Answers come only from the curated corpus and always carry citations.
- Out-of-scope and patient-specific questions are refused with a reason.
- The 200-question harness runs in the repository and reports accuracy and critical errors separately.
- The engine is `off` until the gate is passed, and `active` is impossible before then.
- Unavailability is stated plainly and never resembles an answer.
