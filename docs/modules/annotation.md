# Module: `annotation` — dual DTP annotation (research only)

**Stage 1 · offline · no clinical users.** Requirements: FR-RES-001…007.
Companion: `docs/research/research-data-tools-spec.md`, `docs/ai/dataset-spec.md`.

## Purpose

Produce the **expert-annotated Nigerian DTP dataset** that Engine 1 is trained on: ≥ 3,000 medication
profiles, each annotated independently by two clinical pharmacists, with a senior pharmacist
adjudicating disagreements, at **Cohen's κ ≥ 0.70**.

This module is built **first** (Stage 1), before the clinical platform, for two reasons: Phase 1 of the
study needs it by month 7, and the data model it establishes — patients, medications, DTPs — becomes
the core of the clinical platform.

It is research tooling. It is never shown to a clinical user, and it must be lazy-loaded so it does not
ship in a pharmacist's bundle.

## Screens

1. **Work queue** — profiles assigned to this annotator, with progress and the calibration round
   marked separately.
2. **Profile view** — the de-identified medication profile: demographics by band, conditions,
   medications with doses, relevant clinicals. Read-only.
3. **Annotate** — for each DTP found: category, PCNE cause, affected medicines, severity, rationale,
   confidence. Multiple DTPs per profile; "no DTP found" is an explicit, recordable answer, not an
   empty form.
4. **Annotation manual** — available beside the form, with the category definitions and the worked
   examples for the distinctions that drive κ (`docs/clinical/dtp-taxonomy-and-causes.md`).
5. **Adjudication** (adjudicator only) — both annotations side by side, disagreements highlighted, a
   final label recorded with a rationale.
6. **Agreement report** — Cohen's κ per category with confidence intervals, and whether the ≥ 0.70
   threshold is met.

## Blinding is a permission, not a UI state

Each profile gets two annotators who must not see each other's work. Enforce it in the **query layer**:
a request by annotator A for annotations on profile P returns only A's own. Test it by calling the
endpoint directly with a crafted ID. A UI that merely hides the other annotation is not blinding, and
if blinding fails the κ figure is meaningless — which would invalidate SO2 and, with it, the training
labels.

## Calibration round

The first 100 profiles are a calibration round: annotate, compute κ, and if a category falls below
0.70, revise the annotation manual and repeat. The agreement report must generate automatically —
the Stage 1 exit criterion is "100-profile calibration round completed in the tool; κ report generated
automatically", and a κ computed by hand in a spreadsheet does not satisfy it.

## Adjudication produces the label

Training uses the **adjudicated** label, never a single annotator's. Where both annotators agree, the
agreed label stands; where they disagree, the adjudicator's decision is the label and the disagreement
type is recorded. Disagreement patterns are themselves a finding worth reporting.

## Offline

Annotation happens offline — annotators work in long sessions, sometimes away from connectivity.
Profiles are pre-fetched to the device; annotations queue in the outbox like any other write. Annotation
records are append-only.

## Dataset output

- Site-stratified **70/15/15** train/validation/test split, with **no patient in more than one set**.
- The split is stable and idempotent: re-running produces the same assignment. A drifting split
  silently invalidates every reported metric.
- A dataset card records per-category positive counts. A category with too few positives is flagged for
  `rules_only`, which is a legitimate documented outcome rather than something to paper over.

## Done when

- 100-profile calibration round completed in the tool, with κ per category computed automatically.
- Blinding holds when the API is called directly.
- Adjudication resolves disagreements and produces the training label.
- The split is stratified, stable and leak-free, with a test that asserts no patient straddles two sets.
- The dataset card reports per-category positives.
- The module is absent from a clinical user's bundle.
