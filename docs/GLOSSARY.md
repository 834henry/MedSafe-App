# Glossary

Clinical terms a developer will meet in this codebase, and project terms that have a precise meaning here.
Getting these wrong produces plausible code that is clinically wrong, so check rather than infer.

## Clinical

**ADR — adverse drug reaction.** A harmful, unintended response to a medicine at normal doses. Narrower
than "side effect" in this codebase: an ADR is one of the seven DTP categories and can start a Yellow Form.

**Adherence.** Whether the patient actually takes the medicine as agreed. Non-adherence is DTP category 7.

**ATC.** WHO Anatomical Therapeutic Chemical classification — a hierarchical code per medicine
(e.g. `J01CA04` for amoxicillin). The canonical medicine identifier here.

**CMR — comprehensive medication review.** The structured, whole-regimen review a pharmacist performs.
The container for everything else: medications, DTPs, interventions, follow-up.

**DTP — drug therapy problem.** Any issue with a patient's medicines that interferes with a desired
outcome. The project uses the **Cipolle seven categories** — see `docs/clinical/dtp-taxonomy-and-causes.md`.
The primary trial outcome counts *documented* DTPs, so documentation is the feature, not a by-product.

**EML.** Nigerian Essential Medicines List. Source of generic names and a reference for the assistant.

**ICD-10.** Diagnosis coding standard used for indications.

**MedDRA.** Medical Dictionary for Regulatory Activities — the standard vocabulary for coding reaction
terms on an ADR report. **Licensed**; do not vendor MedDRA data into the repository.

**MTM — medication therapy management.** The pharmacist service this platform supports. Its five core
elements: medication therapy review, personal medication record, medication-related action plan,
intervention and referral, documentation and follow-up.

**Naranjo scale.** A ten-question algorithm scoring how likely a medicine caused a reaction
(definite / probable / possible / doubtful). Engine 3 prompts it; it does not decide it.

**NAFDAC.** National Agency for Food and Drug Administration and Control — the Nigerian regulator.

**NPC.** NAFDAC's National Pharmacovigilance Centre, which receives ADR reports and forwards them to
WHO VigiBase.

**NDPA 2023.** Nigeria Data Protection Act. The privacy law this platform is engineered against.

**PCNE.** Pharmaceutical Care Network Europe. Supplies the *cause* codes (v9.1) that sit under a DTP category.

**Personal medication record (PMR).** The patient-facing list of everything they are taking.

**Pharmacotherapy Workup.** The clinical reasoning sequence applied to every medicine, in this order:
**indication → effectiveness → safety → adherence.** The CMR screen flow must follow it.

**Pharmacovigilance.** Detecting, assessing and preventing adverse effects of medicines once in use.

**Polypharmacy.** Being on many medicines at once (commonly ≥ 5). A risk feature for Engines 1 and 2.

**PRR / ROR.** Proportional reporting ratio / reporting odds ratio. Disproportionality statistics that flag
a possible safety signal from a pile of spontaneous reports. Aggregate-level, never patient-level.

**Reconciliation.** Comparing what the patient is actually taking against what is prescribed, across
settings, and resolving the differences.

**STG.** Nigerian Standard Treatment Guidelines. A curated source for Engine 4.

**Yellow Form.** NAFDAC's ADR reporting form. "e-Yellow Form" is our electronic version.

## Project and engineering

**Alert burden.** Alerts shown per review. A measured secondary outcome — a *lower* number is the goal.
Engine 2 exists to reduce it. Never raise alert volume to look thorough.

**Append-only.** Clinical notes, DTPs, pharmacist decisions and ADR reports are never overwritten or
deleted; corrections are new versions. See `docs/architecture/offline-sync-spec.md`.

**Engine mode.** Per site, per engine, and for Engine 1 per DTP category, one of:
`off` · `silent` (runs, logged, not shown) · `active` (shown) · `rules_only` (deterministic layer only).

**Feature flag.** Per-site switch for a module or engine. Every module is behind one.

**Outbox.** The device-side queue of unsynced writes. Nothing clinical is ever lost to a dead network.

**Pseudonymous.** Patients are identified by a study/site code, never by name or hospital number, in
everything except one access-restricted identifier table in the API.

**rules_only.** The safety fallback when a model misses its threshold. Required by the proposal — build it
*before* any model, not after.

**Silent mode.** The four-week safety run where the AI works but users see nothing. Requires the suggestion
record to exist with `shown_to_user = false`.

**Stepped wedge.** The trial design: all 10 sites start as control, then cross over to the intervention in
4 randomised monthly steps. Means the software must know each site's phase and switch-over date.

**SUS — System Usability Scale.** A 10-item usability questionnaire scored 0–100. Target ≥ 70.

**ULID.** Sortable, client-generatable 26-character identifier. All primary keys, so an offline device can
create records without asking the server.

## Abbreviations in dosing text

PharmRef dosage strings use clinical shorthand. The parser must handle: `PO` (by mouth), `IV`, `IM`, `SC`,
`PR`, `OD`/`daily`, `BD`/`BID` (twice daily), `TDS`/`TID` (three times daily), `QDS`/`QID` (four times
daily), `PRN` (as needed), `stat` (at once), `mg/kg/day`, `max` (ceiling dose).
