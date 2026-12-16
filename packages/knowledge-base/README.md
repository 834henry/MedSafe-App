# Knowledge base

Versioned clinical content shipped to devices for offline use.

```
drugs/          PharmRef seed (931 medications, 57 categories, 11 clinical fields)
interactions/   drug–drug and drug–food pairs: severity, mechanism, management, source
mappings/       generic name ↔ WHO ATC ↔ Nigerian EML
rules/          deterministic DTP rules (dose ranges, renal adjustment, duplication)
references/     curated documents for Engine 4 (EML, STGs, NAFDAC alerts) — licences recorded
CHANGELOG.md    every clinical change with reviewer sign-off
```
Each release gets a semantic version; devices download deltas between versions.
