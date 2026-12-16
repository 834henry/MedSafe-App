#!/usr/bin/env python3
"""Extract the PharmRef drug database from its single-file HTML application.

PharmRef is one HTML document with the whole database inline as `const D=[...]`.
That array is already valid JSON (quoted keys), so the only real work is finding
its bounds without tripping over brackets inside string literals.

Usage:
    python scripts/extract_pharmref.py <path-to-pharmref/index.html> <output-dir>

Writes into <output-dir>:
    drugs/pharmref-drugs-v1.json                    all records, unmodified
    drugs/pharmref-categories-v1.json               category names with counts
    interactions/pharmref-interaction-candidates-v1.json   split pairs, UNREVIEWED

See docs/PHARMREF-RECOVERY.md and docs/architecture/knowledge-base-spec.md.
"""
import collections
import json
import pathlib
import re
import sys

MARKER = "const D=["
EXPECTED_FIELDS = [
    "name", "category", "subcategory", "indications", "mechanism", "dosage",
    "sideEffects", "adverseEffects", "counselling", "foodInteractions",
    "drugInteractions", "contraindications", "brandNames",
]


def find_array(html: str) -> str:
    """Return the JSON text of the `const D=[...]` array."""
    try:
        start = html.index(MARKER) + len(MARKER) - 1  # keep the '['
    except ValueError:
        sys.exit(f"Could not find {MARKER!r}. Has PharmRef's structure changed?")

    depth, in_string, escaped, quote = 0, False, False, ""
    for i in range(start, len(html)):
        c = html[i]
        if in_string:
            if escaped:
                escaped = False
            elif c == "\\":
                escaped = True
            elif c == quote:
                in_string = False
            continue
        if c in "\"'":
            in_string, quote = True, c
        elif c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                return html[start:i + 1]
    sys.exit("Unterminated array: the HTML may be truncated.")


def split_interactions(drugs: list) -> list:
    """Split the free-text drugInteractions field into candidate pairs.

    Output is a WORKLIST for clinical review, not an interaction table.
    `drug_b_matched` is set only when the text names another PharmRef drug;
    everything else names a class or property and needs the class layer.
    """
    by_name = {d["name"].lower(): d["name"] for d in drugs}
    rows = []
    for d in drugs:
        for part in (p.strip() for p in (d.get("drugInteractions") or "").split(";")):
            if not part:
                continue
            m = re.match(r"^([^(]+?)\s*\((.*)\)\s*\.?$", part)
            other, mech = (m.group(1).strip(), m.group(2).strip()) if m else (
                re.sub(r"\.$", "", part).strip(), "")
            if not other:
                continue
            rows.append({
                "drug_a": d["name"],
                "drug_a_category": d["category"],
                "drug_b_text": other,
                "drug_b_matched": by_name.get(other.lower().rstrip(".").strip()),
                "mechanism_or_effect": mech,
                "source": "pharmref_v1_drugInteractions",
                "severity": None,
                "clinical_review_status": "pending",
            })
    return rows


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    drugs = json.loads(find_array(src.read_text(encoding="utf-8", errors="replace")))

    missing = [f for f in EXPECTED_FIELDS if not all(f in d for d in drugs)]
    if missing:
        print(f"WARNING: fields absent from some records: {missing}")
    unexpected = sorted({k for d in drugs for k in d} - set(EXPECTED_FIELDS))
    if unexpected:
        print(f"WARNING: new fields not in the spec: {unexpected} — update the docs")

    categories = collections.Counter(d["category"] for d in drugs)
    pairs = split_interactions(drugs)
    resolved = sum(1 for r in pairs if r["drug_b_matched"])

    def write(rel: str, obj) -> None:
        p = out / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"wrote {p}")

    write("drugs/pharmref-drugs-v1.json", drugs)
    write("drugs/pharmref-categories-v1.json", {
        "generated_from": src.name,
        "drug_count": len(drugs),
        "categories": [{"name": k, "count": v} for k, v in sorted(categories.items())],
    })
    write("interactions/pharmref-interaction-candidates-v1.json", {
        "note": ("Machine-extracted from PharmRef free-text drugInteractions. EVERY row needs "
                 "clinical pharmacist review and a severity before use. Not a validated "
                 "interaction table."),
        "generated_pairs": len(pairs),
        "resolved_pairs": resolved,
        "pairs": pairs,
    })

    print(f"\n{len(drugs)} drugs, {len(categories)} categories, "
          f"{len(pairs)} candidate pairs ({resolved} resolved to a named drug)")
    blank = {f: sum(1 for d in drugs if not str(d.get(f, '')).strip()) for f in EXPECTED_FIELDS}
    print("blank fields:", {k: v for k, v in blank.items() if v})


if __name__ == "__main__":
    main()
