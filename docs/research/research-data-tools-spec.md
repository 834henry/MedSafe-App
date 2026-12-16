# Research data tools specification

The Stage 1 build: the electronic case report form for the baseline audit, and the dual-annotation
tool that creates the AI training dataset. Requirements FR-RES-001…007.

**Build these first.** Phase 1 of the study needs them by month 7, and the data model they establish —
patients, medications, conditions, DTPs — becomes the core of the clinical platform. Building the
clinical platform first and retrofitting research tooling would mean modelling the same entities twice.

## 1. Electronic case report form (eCRF)

Abstracts a retrospective medication profile into `audit_profiles`. Used by trained research assistants
in facility records departments, often without a network.

### Screens

1. **Assignment list** — profiles to abstract, by facility and setting, with progress.
2. **Abstraction form** — sections:
   - *Profile*: site, setting (inpatient / outpatient / community), source record type, sampling date.
   - *Patient*: sex, year of birth, weight, height, serum creatinine, pregnancy, breastfeeding,
     smoking, alcohol, herbal use. **No identifiers, by construction.**
   - *Conditions*: ICD-10 coded, with onset and status.
   - *Medications*: knowledge-base search, dose, unit, route, frequency, duration, start and stop dates,
     indication, source, adherence estimate if recorded.
   - *Notes*: clinically relevant free text, screened for identifiers on save.
3. **Quality check** — completeness summary before marking `complete`; a supervisor marks `qa_passed`.

### De-identification at source

The form must make storing an identifier **impossible**, not merely discouraged:

- No name, address, hospital number or phone field exists in the schema.
- A study code is generated per profile, unique within the site.
- Dates are shifted by a per-patient offset generated and held **server-side only**. Intervals are
  preserved; linkage to a real encounter is broken. The offset never appears in an export.
- Free text is screened on save for identifier-shaped content (long digit strings, capitalised name
  patterns, phone formats) and flagged for human review before `complete`.
- Validate on write, server-side. A client-side check is a convenience, not a control.

### Offline

Fully offline — records departments frequently have no connectivity. Profiles queue in the outbox.
Abstraction sessions are long, so drafts checkpoint continuously.

### Quality

- Double abstraction of a random 5–10% sample, with a discrepancy report. Abstraction error is a
  separate problem from annotation disagreement, and conflating them hides data-quality issues.
- Required-field completeness shown live.
- A supervisor QA step before a profile enters the annotation queue.

## 2. Dual annotation tool

Specified as a module in `docs/modules/annotation.md`. The essentials, restated because they are the
parts most easily got wrong:

- **Two annotators per profile, each blind to the other.** Enforced in the query layer, verified by
  calling the API directly with a crafted ID. If blinding leaks, κ is meaningless and SO2 fails.
- Seven Cipolle categories + PCNE v9.1 causes, against a **written annotation manual** that is
  available beside the form.
- "No DTP found" is an explicit, recorded answer.
- Multiple DTPs per profile.
- Each annotation records severity, affected medicines, rationale, confidence and duration.
- **Adjudication by a senior clinical pharmacist** produces the training label.
- Annotations are append-only.

## 3. Agreement reporting

Automatic, not a spreadsheet. The Stage 1 exit criterion is a κ report the tool generates.

Per category: observed agreement, expected agreement, **Cohen's κ with 95% CI**, n profiles, and
whether κ ≥ 0.70.

Report observed agreement next to κ always. κ is prevalence-sensitive: a rare category can show high
raw agreement and a poor κ. Presenting κ alone invites the wrong conclusion — that annotators disagree
when in fact the category is simply rare.

### Calibration round

The first 100 profiles. Compute κ; where a category falls below 0.70, revise the annotation manual,
retrain the annotators, and repeat with fresh profiles. Record each round — the progression is itself
reportable and strengthens the methods section.

## 4. Dataset export

- Site-stratified **70/15/15**, **no patient in more than one set**, stable and idempotent (derive the
  assignment from a hash of the stable ID with a fixed salt).
- CI test asserting the patient-ID intersection across splits is empty.
- Per-category positive counts per split.
- The two Ekiti sites are **excluded entirely** — they are the external validation set and must never be
  touched before the final evaluation.
- Export writes a **dataset card** (`docs/ai/dataset-spec.md`).
- Research data is never committed; `ml/data/` is git-ignored.

## 5. Survey and qualitative data

Out of the platform's scope, recorded here so nobody builds them twice:

- The Phase 1 survey (n ≥ 217) runs in **KoboToolbox**, offline-capable, as the proposal specifies.
- Interviews and focus groups are audio-recorded on the budgeted voice recorders, transcribed, and
  analysed in **NVivo**.
- Statistical analysis runs in **R** (and SPSS for the survey), with analysis code in `research/analysis`.

What the platform must provide is the de-identified **export** these analyses consume, in a shape that
loads into R without reshaping. Build the export to the analysis plan, not to whatever the database
happens to look like.

## Done when

- A research assistant abstracts a profile offline, with no way to enter an identifier, and it syncs.
- A 5% double-abstraction sample produces a discrepancy report.
- Two annotators annotate the same profile without being able to see each other's work, verified at the
  API.
- An adjudicator resolves a disagreement and the adjudicated label is what the export carries.
- The 100-profile calibration round produces a κ report automatically, per category, with CIs.
- The split is stratified, stable, leak-free and tested; the dataset card is generated.
