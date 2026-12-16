# Knowledge base specification — `packages/knowledge-base`

Versioned clinical content, shipped as files, imported into MySQL, and snapshotted onto devices.
It is **data under clinical governance**, not code. Every change needs a clinical pharmacist's
sign-off recorded in `CHANGELOG.md`.

## Seed content (already in the repository)

| File | Rows | Status |
|---|---|---|
| `drugs/pharmref-drugs-v1.json` | 931 | Validated as a drug information reference (S-CVI/Ave 0.979). Usable as reference content. |
| `drugs/pharmref-categories-v1.json` | 57 | — |
| `interactions/pharmref-interaction-candidates-v1.json` | 3,836 | **Not validated. Must not drive an alert until reviewed.** |

Provenance and extraction method: `docs/PHARMREF-RECOVERY.md`.

## Versioning

- A version is a date-based string: `2026.01.0`.
- `kb_versions` records version, checksum, release notes, approver, released_at.
- A device records the version it holds; `/kb/delta?from=` returns only what changed. Metered 4G makes
  full re-downloads unacceptable after the first install.
- A version is immutable once released. Corrections ship as a new version.
- Clinical content is never edited directly in the database. Files are the source; the database is a
  projection. A hot fix applied only in MySQL will be silently reverted by the next import.

## Tables

### `kb_drugs`
`id`, `kb_version`, `generic_name`, `atc_code`, `category`, `subcategory`, `brand_names` (JSON),
`indications`, `mechanism`, `dosage_text`, `side_effects`, `adverse_effects`, `counselling`,
`food_interactions_text`, `drug_interactions_text`, `contraindications`, `is_on_nigerian_eml`,
`eml_level`, `source` (`pharmerf_v1|curated|eml|stg`).

The thirteen PharmRef fields map one-to-one onto the text columns. **ATC codes are not in PharmRef** —
mapping all 931 medicines to ATC is a Stage 3 task and a prerequisite for Engine 1 features.

### `kb_drug_classes` and `kb_drug_class_members`
The piece PharmRef does not have, and the reason a flat pair table will not work.

`kb_drug_classes`: `id`, `code`, `label`, `kind` (`atc|pharmacological|mechanistic|risk_property`).

Codes the seed data demands (derived from the unresolved interaction terms — see below):
`NSAID`, `MAOI`, `SSRI`, `TCA`, `BETA_BLOCKER`, `ACE_INHIBITOR`, `ARB`, `CCB`, `DIURETIC_THIAZIDE`,
`DIURETIC_LOOP`, `DIURETIC_POTASSIUM_SPARING`, `ANTICOAGULANT`, `ANTIPLATELET`, `STATIN`,
`CORTICOSTEROID`, `AMINOGLYCOSIDE`, `MACROLIDE`, `FLUOROQUINOLONE`, `AZOLE_ANTIFUNGAL`,
`CYP3A4_INHIBITOR`, `CYP3A4_INDUCER`, `CYP2D6_INHIBITOR`, `CYP2C9_INHIBITOR`, `P_GP_INHIBITOR`,
`QT_PROLONGING`, `CNS_DEPRESSANT`, `ANTICHOLINERGIC`, `NEPHROTOXIC`, `HEPATOTOXIC`,
`SEROTONERGIC`, `POTASSIUM_RAISING`, `LIVE_VACCINE`, `IMMUNOSUPPRESSANT`.

`kb_drug_class_members`: `kb_drug_id`, `kb_class_id`, `assigned_by`, `assigned_at`, `is_reviewed`.

A drug belongs to many classes. Class membership is clinical judgement and needs the same sign-off as
any other content.

### `kb_interactions`
`id`, `kb_version`,
`side_a_type` (`drug|class`), `side_a_ref`, `side_b_type` (`drug|class`), `side_b_ref`,
`severity` (`minor|moderate|major|contraindicated`),
`mechanism`, `clinical_effect`, `management`, `onset` (`rapid|delayed|unspecified`),
`evidence_level` (`theoretical|case_report|study|established`),
`is_onc_high_priority` (boolean — the ONC high-priority list the proposal commits to),
`source`, `reviewed_by`, `reviewed_at`.

Either side may be a class. Resolution at query time: expand the patient's medicines to
`{drug ids} ∪ {class ids}`, then match pairs. Both directions must match — store once, query
symmetrically.

### `kb_food_interactions`
`id`, `kb_version`, `side_a_type`, `side_a_ref`, `substance`
(`alcohol|grapefruit|dairy|tyramine_rich|high_fat_meal|caffeine|vitamin_k_rich|herbal:<name>`),
`severity`, `clinical_effect`, `management`, `source`, `reviewed_by`.

Herbal medicine is explicitly in scope — `patients.uses_herbal_medicines` exists for this reason.

### `kb_dose_rules` and `kb_renal_rules`
Feed rules R-010 and R-020 in `docs/clinical/rules-catalogue.md`.

`kb_dose_rules`: `id`, `kb_drug_id`, `indication_icd10` (nullable), `population`
(`adult|paediatric|elderly|pregnancy|lactation`), `route`,
`min_single_dose_mg`, `max_single_dose_mg`, `max_daily_dose_mg`, `max_doses_per_day`,
`weight_based_mg_per_kg_per_day`, `max_duration_days`, `source`, `reviewed_by`.

`kb_renal_rules`: `id`, `kb_drug_id`, `crcl_min`, `crcl_max`, `action`
(`no_change|reduce_dose|extend_interval|avoid|monitor`), `adjusted_dose_text`, `source`, `reviewed_by`.

**These cannot be extracted reliably from PharmRef's `dosage` free text.** Parsing "250-500 mg PO TDS
or 875 mg PO BD for 5-10 days" to a machine rule is a curation task with clinical review, not a regex.
Treat any automated first pass as a draft for a pharmacist to approve, and record coverage: a dose rule
that exists for only part of the formulary must not make the rule engine look complete.

### `kb_rules`
Registry of the deterministic rules: `id` (`R-###`), `kb_version`, `dtp_category`, `title`,
`description`, `severity_default`, `implementation_ref`, `is_active`, `reviewed_by`.

Rules are code (testable, in the repository); this table is their clinical registration and the
switchboard that lets a category run `rules_only`.

## Turning the interaction candidates into a usable table (Stage 3)

The extraction produced 3,836 candidate pairs; **855 resolve to a named PharmRef drug** and the rest
name a class or property. Highest-frequency unresolved terms and where they go:

| Term | Occurrences | Resolution |
|---|---|---|
| NSAIDs | 77 | class `NSAID` |
| QT-prolonging drugs | 67 | class `QT_PROLONGING` |
| Lithium | 62 | drug (add to formulary if absent) |
| Live vaccines | 61 | class `LIVE_VACCINE` |
| Rifampicin | 56 | drug, also class `CYP3A4_INDUCER` |
| MAOIs | 55 | class `MAOI` |
| Alcohol | 44 | **food/substance** table, not drug–drug |
| Ciclosporin | 42 | drug, also `IMMUNOSUPPRESSANT`, `NEPHROTOXIC` |
| Beta-blockers | 37 | class `BETA_BLOCKER` |
| Alcohol/CNS depressants | 37 | split: substance + class `CNS_DEPRESSANT` |
| CNS depressants | 30 | class `CNS_DEPRESSANT` |
| CYP3A4 inhibitors | 27 | class `CYP3A4_INHIBITOR` |

Procedure:
1. Build `kb_drug_classes` and assign membership for all 931 drugs (clinical review).
2. Re-resolve each candidate's `drug_b_text` to a drug, a class or a food/substance. Keep a
   `term_synonyms` mapping file so the step is reproducible rather than a one-off cleanup.
3. Deduplicate: the same pair appears from both directions with different wording. Merge, keeping the
   more specific mechanism text.
4. Assign a severity to every surviving row. **No severity, no alert** — a null severity must fail import.
5. Merge in the ONC high-priority list and set `is_onc_high_priority`.
6. Clinical pharmacist review, recorded per row in `reviewed_by` / `reviewed_at`.
7. Report coverage honestly: pairs reviewed, pairs pending, formulary drugs with no interaction data.

Step 4 is the gate that keeps alert fatigue in check. The proposal's whole argument against existing
checkers is that they fire low-value alerts; importing 3,836 unreviewed, unseverity-rated pairs would
reproduce exactly that failure.

## Device snapshot

- Built as a compact bundle (drugs + classes + reviewed interactions + rules), under 15 MB.
- Checksummed; a device verifies before use and re-fetches on mismatch.
- Delta updates by version; the device never holds two versions at once.
- Text fields the device does not need for offline work can be fetched on demand, but
  `indications`, `dosage_text`, `contraindications`, `food_interactions_text` and `counselling`
  must be available offline — they are what a pharmacist needs at the counter.

## Governance checklist for any content change

1. Change made in the files under `packages/knowledge-base`, never in the database.
2. Reviewed and signed off by a named clinical pharmacist.
3. `CHANGELOG.md` entry: version, what changed, who approved, date, source reference.
4. New `kb_version` released with a checksum.
5. Import run; coverage report regenerated.
6. If a rule or severity changed, the affected rules' tests updated in the same commit.
