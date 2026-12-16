# PharmRef recovery report

**Question asked:** can the PharmRef codebase be recovered for reuse in MEDSAFE-NG?
**Answer: yes, completely.** Nothing needed reverse-engineering.

## Where the code actually is

| Thing | Location | Notes |
|---|---|---|
| Full source | `C:\Users\messi\pharmref\index.html` | 1,559,888 bytes. One file. |
| Version control | `C:\Users\messi\pharmref\.git` | Branch `main`, remote `origin` configured and pushed |
| Deployment | `https://pharmref.netlify.app/` | Netlify static/Edge hosting of that same file |

PharmRef is a **single-file static application**: one HTML document holding the stylesheet, the whole
drug database as an inline `const D=[…]` JSON array, and the search engine as plain ES2015+ JavaScript.
There is no bundler, no framework, no build step, no backend and no API. The only external request is
a Google Fonts stylesheet (Instrument Serif, Figtree).

This matters for MEDSAFE-NG: the asset worth carrying forward is the **data and the search logic**, not
the application shell. MEDSAFE-NG's web app is React + TypeScript (ADR / proposal §8), so PharmRef's
DOM code is reference material, not code to import.

## What the search engine does (worth porting, not copying)

Functions in the deployed file: `levenshtein`, `bestWordDistance`, `fuzzyThreshold`, `scoreDrug`,
`render`, `loadMore`, `toggle`, `clearAll`, `hl` (match highlighting), `esc` (HTML escaping).

The ranking model is a tiered score: exact name match ranks highest, then name prefix, then
fuzzy name match within a length-dependent Levenshtein threshold, then a flat score of 100 for a
substring hit in any of nine text fields (`indications`, `mechanism`, `dosage`, `sideEffects`,
`adverseEffects`, `drugInteractions`, `contraindications`, `counselling`, `foodInteractions`).

This typo tolerance is the behaviour the PharmRef evaluation study measured (SUS 74.04, n = 300).
**Reproduce the behaviour in the MEDSAFE-NG medication picker** (`docs/modules/cmr.md`, FR-CMR-020) so the
usability gain is not lost. Port it as a tested TypeScript module; do not paste the DOM-coupled original.

## What was extracted into the repository

Committed under `packages/knowledge-base/`:

| File | Rows | Content |
|---|---|---|
| `drugs/pharmref-drugs-v1.json` | 931 | Every drug record, all 13 fields, unmodified |
| `drugs/pharmref-categories-v1.json` | 57 | Category names with drug counts |
| `interactions/pharmref-interaction-candidates-v1.json` | 3,836 | Machine-split interaction candidates — **not clinically validated** |

### The 13 per-drug fields

`name`, `category`, `subcategory`, `indications`, `mechanism`, `dosage`, `sideEffects`,
`adverseEffects`, `counselling`, `foodInteractions`, `drugInteractions`, `contraindications`, `brandNames`

Completeness check on extraction: all 931 records carry all 13 fields non-empty, except `subcategory`,
which is blank for 13 records. 57 categories, 400 distinct subcategories. Largest categories:
antineoplastics (59), antibiotics (48), antihypertensives (44), antidiabetics (39), analgesics (30).

Note the proposal says eleven fields; it is thirteen. See `docs/proposal/PROPOSAL-EXTRACT.md` §13.

### The interaction candidates, and their one real problem

`drugInteractions` is prose, semicolon-separated, usually `Drug (mechanism or effect)`. Splitting it
yields 3,836 candidate pairs, but **only 855 resolve to another named PharmRef drug**. The rest name a
*class or property*, not a product:

> NSAIDs (77), QT-prolonging drugs (67), Lithium (62), Live vaccines (61), Rifampicin (56), MAOIs (55),
> Alcohol (44), Ciclosporin (42), Beta-blockers (37), CNS depressants (30), CYP3A4 inhibitors (27)

So the interaction checker cannot be a flat pair table. Stage 3 needs a **class-resolution layer**:
a drug belongs to one or more interaction classes (ATC-derived, plus pharmacological groupings such as
`NSAID`, `MAOI`, `CYP3A4_INHIBITOR`, `QT_PROLONGING`, `CNS_DEPRESSANT`), and a rule may name either a
drug or a class on each side. This is specified in `docs/architecture/knowledge-base-spec.md`.

Some entries are also not drugs at all (alcohol, live vaccines, grapefruit juice in `foodInteractions`) —
they belong to the drug–food and drug–substance tables.

## Conditions of use

- PharmRef is the team's own work (TMT, Suleiman, Owonaro), with two manuscripts submitted. Reuse inside
  MEDSAFE-NG is reuse of the team's own content; record it as such in publications and model cards.
- PharmRef content was validated as a **drug information reference** (S-CVI/Ave 0.979). It was *not*
  validated as a machine-readable interaction table or a dosing rules engine. Every derived artefact —
  interaction severities, dose ranges, renal cut-offs — needs fresh clinical pharmacist sign-off recorded
  in `packages/knowledge-base/CHANGELOG.md` before it can drive an alert.
- The extracted files are **v1 of a versioned knowledge base**, not a live dependency. PharmRef may change;
  MEDSAFE-NG pins a version.

## How to re-run the extraction

If PharmRef is updated and you need a fresh v2:

```bash
# from a checkout of the pharmref repo
python scripts/extract_pharmref.py path/to/pharmref/index.html packages/knowledge-base/
```

The extraction is a balanced-bracket scan from the literal `const D=[` to its matching `]`, honouring
JavaScript string escapes, then `json.loads` — the array is already valid JSON with quoted keys.
Write that script in Stage 3; the algorithm is one page and is described here so it need not be rediscovered.
