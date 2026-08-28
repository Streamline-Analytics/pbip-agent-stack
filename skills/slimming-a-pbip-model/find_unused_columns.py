#!/usr/bin/env python3
"""Unused-column detector for a PBIP semantic model (slimming-a-pbip-model skill).

Read-only. Classifies every imported column as USED / REVIEW / SAFE.
Usage: python3 find_unused_columns.py "Power BI/<Name>" [--json out.json]
"""
import json
import re
import sys
from pathlib import Path


def unquote(s: str) -> str:
    s = s.strip()
    return s[1:-1] if len(s) >= 2 and s[0] == "'" and s[-1] == "'" else s


def main() -> int:
    root = Path(sys.argv[1])
    model_dir = next(root.glob("*.SemanticModel"))
    report_dir = next(iter(root.glob("*.Report")), None)
    tables_dir = model_dir / "definition" / "tables"

    tables = {}          # table -> {"columns": {col: {...}}, "dax": str, "m": str, "raw": str}
    hard_used = set()    # (table, col) structurally used
    all_dax_m = []       # every DAX + M text blob in the model (for bare-name scan)

    col_re = re.compile(r"^\tcolumn\s+(?:'([^']+)'|([^\s=]+))(\s*=)?", re.M)
    meas_re = re.compile(r"^\tmeasure\s+(?:'([^']+)'|([^\s=]+))\s*=", re.M)

    for f in sorted(tables_dir.glob("*.tmdl")):
        raw = f.read_text(encoding="utf-8", errors="replace")
        tname_m = re.search(r"^table\s+(.+?)\s*$", raw, re.M)
        if not tname_m:
            continue
        tname = unquote(tname_m.group(1))
        if tname.startswith(("LocalDateTable_", "DateTableTemplate_")):
            continue
        cols = {}
        for m in col_re.finditer(raw):
            cname = m.group(1) or m.group(2)
            cols[cname] = {"calculated": bool(m.group(3))}
        is_field_param = "ParameterMetadata" in raw
        tables[tname] = {"columns": cols, "raw": raw, "field_param": is_field_param}
        all_dax_m.append(raw)

        # structural: sortByColumn, hierarchy levels, variations
        for m in re.finditer(r"sortByColumn:\s*(?:'([^']+)'|(\S+))", raw):
            hard_used.add((tname, m.group(1) or m.group(2)))
        for m in re.finditer(r"^\t\t\tcolumn:\s*(?:'([^']+)'|(\S+))", raw, re.M):
            hard_used.add((tname, m.group(1) or m.group(2)))
        if is_field_param:
            for c in cols:
                hard_used.add((tname, c))

    # relationships + roles + model-level files
    defn = model_dir / "definition"
    for extra in ["relationships.tmdl", "model.tmdl", "expressions.tmdl"]:
        p = defn / extra
        if p.exists():
            all_dax_m.append(p.read_text(encoding="utf-8", errors="replace"))
    for p in (defn / "roles").glob("*.tmdl") if (defn / "roles").exists() else []:
        all_dax_m.append(p.read_text(encoding="utf-8", errors="replace"))

    rel_p = defn / "relationships.tmdl"
    if rel_p.exists():
        rraw = rel_p.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"(?:from|to)Column:\s*(?:'([^']+)'|([^.\s]+))\.(?:'([^']+)'|(\S+))", rraw):
            hard_used.add((unquote(m.group(1) or m.group(2)), unquote(m.group(3) or m.group(4))))

    model_text = "\n".join(all_dax_m)
    report_text = ""
    if report_dir:
        for f in (report_dir / "definition").rglob("*.json"):
            if "cultures" in f.parts:
                continue
            report_text += f.read_text(encoding="utf-8", errors="replace")

    # real report-layer bindings: paired (Entity, Property) — queryRefs can be STALE ALIASES
    pair_re = re.compile(r'"Entity":\s*"([^"]+)"\s*\}\s*\}\s*,\s*"Property":\s*"([^"]+)"', re.S)
    report_pairs = {(e.lower(), pr.lower()) for e, pr in pair_re.findall(report_text)}

    results = []
    for tname, t in tables.items():
        own_raw = t["raw"]
        for cname, meta in t["columns"].items():
            key = (tname, cname)
            esc_c = re.escape(cname)
            esc_t = re.escape(tname)
            verdict, why = None, []

            if key in hard_used:
                verdict, why = "USED", ["structural (relationship/sortBy/hierarchy/param)"]
            else:
                # qualified DAX/M refs anywhere in the model: 'Table'[Col] or Table[Col]
                qual = re.compile(r"'?" + esc_t + r"'?\s*\[\s*" + esc_c + r"\s*\]", re.I)
                other_model = model_text.replace(own_raw, "")
                own_wo_self = re.sub(r"^\tcolumn\s+(?:'" + esc_c + r"'|" + esc_c + r")\b.*$", "", own_raw, flags=re.M)
                if qual.search(other_model) or qual.search(own_wo_self):
                    verdict, why = "USED", ["qualified DAX/M reference"]
                elif report_dir and (tname.lower(), cname.lower()) in report_pairs:
                    verdict, why = "USED", ["report-layer (Entity,Property) binding"]
                else:
                    bare = re.compile(r"\[\s*" + esc_c + r"\s*\]", re.I)
                    quoted_in_m = re.compile(r'"' + esc_c + r'"')
                    hits = []
                    if bare.search(own_wo_self) or bare.search(other_model):
                        hits.append("bare [name] in DAX/M")
                    if quoted_in_m.search(other_model):
                        hits.append('quoted "name" in another query/M')
                    if report_dir and re.search(r"\b" + esc_c + r"\b", report_text, re.I):
                        hits.append("bare name in report JSON")
                    if hits:
                        verdict, why = "REVIEW", hits
                    else:
                        verdict, why = "SAFE", ["zero references, qualified or bare"]
            results.append({"table": tname, "column": cname,
                            "calculated": meta["calculated"], "verdict": verdict, "why": why})

    counts = {}
    for r in results:
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
    print(f"Model: {model_dir.name} — {len(results)} columns across {len(tables)} tables")
    print(f"Verdicts: {counts}")
    for v in ["SAFE", "REVIEW"]:
        rows = [r for r in results if r["verdict"] == v]
        if rows:
            print(f"\n== {v} ({len(rows)}) ==")
            for r in rows:
                print(f"  {r['table']}[{r['column']}]" + ("  (calc)" if r["calculated"] else "")
                      + ("" if v == "SAFE" else "  <- " + "; ".join(r["why"])))
    if "--json" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--json") + 1])
        out.write_text(json.dumps(results, indent=1))
        print(f"\nwritten: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
