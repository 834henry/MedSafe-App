# Module: `cmr` — comprehensive medication review

**Stage 2 · offline · the container every other clinical module hangs off.**
Requirements: FR-CMR-001…006, FR-PAT-001…010.

## Purpose

The structured review a pharmacist performs on a patient's whole regimen, following the
**Pharmacotherapy Workup**: indication → effectiveness → safety → adherence. A review is the unit of
work and the parent of DTPs, alerts, notes and follow-ups.

## Screens

1. **Patient list** — site-scoped, pseudonymous, searchable by study code. Offline-first; never a
   network spinner. Shows open reviews and overdue follow-ups.
2. **Patient summary** — demographics (pseudonymous), conditions, allergies, active medications,
   calculated creatinine clearance with its inputs visible, herbal/OTC flags. A single, audited
   "Reveal identifiers" action for the roles allowed it.
3. **Medication editor** — add, change, stop. Knowledge-base search with PharmRef's typo-tolerant
   ranking; dose, route, frequency, duration, indication, source, adherence estimate. Normalises
   `frequency_per_day` and `daily_dose_mg` on save.
4. **Workup** — four explicit steps, each listing the medicines in question:
   - *Indication*: is there a valid indication for each? Any condition untreated?
   - *Effectiveness*: is each the right drug, at a dose that can work?
   - *Safety*: contraindications, interactions, adverse effects, monitoring.
   - *Adherence*: is the patient taking it, and can they?
   Each step surfaces the relevant rule findings and, when active, Engine 1 suggestions. The
   pharmacist records DTPs from here (the `dtp` module's UI, embedded via the event bus).
5. **Reconciliation** — two medication lists side by side, differences highlighted, each resolved
   explicitly with the resolution recorded.
6. **Personal medication record** — printable, plain language: what each medicine is for and how to
   take it. Patient-facing wording, not clinical shorthand.
7. **Review summary** — DTPs found, interventions, follow-ups, time taken. Completion blocked while
   any workup step is unticked.

## Offline behaviour

Fully offline. Everything above works with the radio off: knowledge-base search runs against the
device snapshot, rules run locally, Engine 1 runs on-device. Drafts checkpoint on field blur and on
`visibilitychange`, so a power cut costs at most the field being typed; on restart the app offers to
resume.

## Normalisation (the part that quietly matters)

The rule engine and Engine 1 must never re-parse free text at inference time. On save, `cmr`:

- resolves the medicine to `kb_drug_id` and `atc_code` where possible,
- converts the dose to `daily_dose_mg` where the unit allows,
- maps the frequency code to `frequency_per_day`,
- records what it could **not** resolve, so coverage reporting is honest.

Unit conversions live in one shared utility in `core/`. Duplicated conversion logic is how dosing bugs
get into a clinical tool.

## Events

Publishes `ReviewStarted`, `MedicationAdded`, `MedicationChanged`, `ReviewCompleted`.
Consumes nothing — `cmr` must work with every other module switched off.

## Training mode

With `is_training_mode` set, the review uses dummy patients for Stage 8 site training. These rows must
be invisible to every KPI query, dashboard and export. Write that exclusion once, in a shared scope,
and test it — training data in the primary outcome would be unrecoverable.

## Done when

- A pharmacist completes a full review on a tablet in airplane mode and it syncs correctly on
  reconnection (the Stage 2 exit criterion).
- A review cannot be completed with a workup step unticked.
- `duration_seconds` is populated and matches observed time.
- Medication search returns sensible results for a misspelled drug name, and the ranking has unit tests.
- Normalisation populates `frequency_per_day` and `daily_dose_mg`, and reports what it could not resolve.
- No identifier appears in the patient list, any export, or any AI payload.
