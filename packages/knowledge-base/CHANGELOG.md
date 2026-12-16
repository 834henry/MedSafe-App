# Knowledge base changelog

Every content change needs a named clinical pharmacist's sign-off. Record it here: version, what
changed, who approved it, the date, and the source reference.

## Unreleased — PharmRef seed imported

**Status: seed data, not yet a released `kb_version`.** Nothing here may drive a clinical alert until
reviewed as described below.

| File | Rows | Review status |
|---|---|---|
| `drugs/pharmref-drugs-v1.json` | 931 | Validated as a drug information reference (S-CVI/Ave 0.979, 15-member expert panel). Usable as reference content. |
| `drugs/pharmref-categories-v1.json` | 57 | — |
| `interactions/pharmref-interaction-candidates-v1.json` | 3,836 | **Unreviewed.** Machine-split from free text. No severities. Must not generate an alert. |

Provenance and extraction method: `docs/PHARMREF-RECOVERY.md`.
Content specification and the review procedure: `docs/architecture/knowledge-base-spec.md`.

### Outstanding before a first release

- [ ] Map all 931 medicines to WHO ATC codes (prerequisite for Engine 1 features)
- [ ] Build `kb_drug_classes` and assign membership (2,981 candidate pairs name a class, not a drug)
- [ ] Re-resolve candidate pairs to drug / class / food-substance; deduplicate both directions
- [ ] Assign a severity to every surviving interaction — **no severity, no alert**
- [ ] Merge the ONC high-priority interaction list; set `is_onc_high_priority`
- [ ] Curate `kb_dose_rules` and `kb_renal_rules` (cannot be parsed reliably from the free-text `dosage` field)
- [ ] Flag medicines on the Nigerian EML, with level
- [ ] Clinical pharmacist sign-off recorded per row
- [ ] Coverage report: rows reviewed, rows pending, formulary drugs with no interaction or dose data
