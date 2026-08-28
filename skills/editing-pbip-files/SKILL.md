---
name: editing-pbip-files
description: Mechanical rules for editing PBIP report JSON and TMDL by script without breaking it. Use whenever repointing a measure, renaming a page/chart, adding measures, or bulk-editing visual.json / *.tmdl.
---

# Editing PBIP files by script

Every rule here was paid for in a failed review round or a broken validate. Read the section you need before writing the script, not after.

**Meta-rule:** read your script's own output before you write the summary. A `replace` that reports zero substitutions is a *failed edit*, not a no-op.

---

## 0. Desktop will not open

`pbir validate` can print Valid while Desktop refuses to load. Do not tell the operator to open until `validate_pbip.py` is exit 0. Load-bearing:

| File | Must be | Desktop error if not |
|---|---|---|
| `definition/database.tmdl` | `compatibilityLevel: 1606` | minimal compatibility level of 1606 needed for ValueFilterBehavior |
| `definition/model.tmdl` | `culture: en-US` | Culture and Collation may be changed only before other objects exist |
| each `tables/*.tmdl` | measure names ≠ column names on the same table (case-insensitive) | measure cannot be created — column with same name exists |
| each `tables/*.tmdl` | column `dataType` / `lineageTag` / `summarizeBy` at **2 tabs** (never 1) | UnknownKeyword / dataType not supported in current context |
| `definition/expressions.tmdl` `CsvFolder` | Windows absolute path (`W:\\<repo>\\tmp\\pbi-csv`) | supplied file path must be a valid absolute path |

`sourceQueryCulture` may stay local (e.g. `en-AU`). That is **not** the model culture. Do not "fix" locale by setting `culture: en-AU`.

Full gate: **`pbir-validate`**.

---

## 1. Line endings — CRLF

PBIP files are **CRLF**. Python text-mode write emits **LF** and silently converts the whole file, burying the real change in churn.

```python
from pathlib import Path
p = Path(f)
raw = p.read_bytes()
assert raw.count(b"\n") == raw.count(b"\r\n"), f"{f} is not pure CRLF going in"
s = raw.decode("utf-8")
# ... edit s ...
p.write_bytes(s.encode("utf-8"))          # bytes in, bytes out — never open(f,"w")
```

If you rebuild via `json.dumps` (emits `\n`), re-apply CRLF:

```python
out = json.dumps(d, indent=2, ensure_ascii=False)
p.write_bytes(out.replace("\n", "\r\n").encode("utf-8"))
```

Multi-line search strings must use `\r\n`. Prefer anchored text substitution over a `json.dumps` round-trip — rewriting visuals buries the change in reformatting.

Verify after every write:

```bash
git diff --name-only | while read f; do
  /usr/bin/python3 -c "
d=open('''$f''','rb').read()
print(('OK ' if d.count(b'\n')==d.count(b'\r\n') else 'BAD'), '''$f'''.split('/')[-1])"
done
git diff --stat --ignore-cr-at-eol
```

Some trees are mixed CRLF/LF per file — assert each file keeps *its own* convention against HEAD rather than forcing CRLF everywhere.

---

## 2. Repointing a measure — four keys, three jobs

| Key | Job | Change it? |
|---|---|---|
| `field.Measure.Property` | **The binding. Truth.** | **Yes — always** |
| `displayName` | User-visible legend / column caption / axis / tooltip | **Yes** |
| `nativeQueryRef` | field label fallback | Yes, for consistency |
| `queryRef` | stale display alias | **No** |
| `objects.*.selector.metadata` | pairs with `queryRef` for series format | **No** |

Leave `queryRef` and `selector.metadata` alone, together. Half-renaming orphans conditional formatting and column widths.

### Before you claim a change affects a page: prove the binding

`queryRef` survives a measure-swap as a stale alias. Never reason about blast radius, and never write Release Notes about a page's numbers, off a `queryRef` read.

```bash
# in <Report>.Report/definition — the ONLY honest "is this measure live?"
grep -rho '"Property": "[^"]*"' pages/*/visuals/*/visual.json | sed 's/.*"Property": "//;s/"$//' | sort -u
```

A measure family absent from that list is unbound legacy. Repairing it is insurance, **not** a number-mover — say so in Release Notes.

**If you skip `displayName` the chart works and shows the wrong label.** Every static gate passes it. A projection with no `displayName` falls back to the raw measure name — sweep siblings after any repoint.

Walk `visual.query.queryState` only when checking `displayName`.

### The `sortDefinition` trap

`visual.query.sortDefinition.sort[]` looks like a projection but **rejects** `displayName`. Injecting one fails `pbir validate`. Scope walks to `queryState`. Strip if you already did it:

```python
for s in (d.get("visual",{}).get("query",{}).get("sortDefinition",{}).get("sort") or []):
    s.pop("displayName", None)
```

---

## 3. Slicing markdown or TMDL by heading — prefix collision

`s.index("### ")` matches inside `"#### "`. Anchor on the newline **and** assert endpoints:

```python
i = s.index("\n### `tbl`")
j = s.index("\n### ", i + 10)          # not "### "
```

For TMDL, assert the anchor line is exactly what you expect before inserting.

---

## 4. Adding a measure to TMDL

**Who writes the DAX.** New measure logic, CALCULATE filter shape, USERELATIONSHIP, time intelligence, Actual/Budget/Last-Month/Last-Year families, ratios, and scoped variants belong with a strong DAX author (Claude as a model family is fine). Copy-a-sibling / `formatString` / `displayFolder` / `lineageTag` / bind an existing measure (`Property` + `displayName`) is fine for thinner agents. Live-verify before wiring visuals.

- Measure and `///` description: **1 tab**. Expression body: **3 tabs**. `displayFolder` / `lineageTag`: **2 tabs**. `formatStringDefinition` body: **4 tabs**.
- `///` only at measure level. **No** free-standing `//` at table or measure level.
- Multiline strings: opening `"` on the `=` line, **every** content line at exactly 3 tabs, blank separator lines get 3 tabs, closing `"` on its own line, inner quotes `""`.
- `lineageTag` must be unique. One blank line between measures, not two.
- ASCII hyphen `-` in PBIP text (titles, notes, comments) — no em/en dashes.

---

## 5. DAX filter forms — plain boolean vs KEEPFILTERS

```dax
CALCULATE ( [M], tbl[col] <> "x" )                  -- REPLACES filters on col
CALCULATE ( [M], KEEPFILTERS ( tbl[col] <> "x" ) )  -- INTERSECTS
```

Mixing the two across a numerator and denominator makes a ratio compare two populations. Grep the page `filterConfig` for `isLockedInViewMode` on that column before choosing a form. Match the form you are mirroring, or knowingly document why not.

---

## 6. Repointing one column of a matrix breaks the matrix

If a matrix is a waterfall (components sum to total), rescope **every** component or stop claiming it is a decomposition. Thin wrappers beat editing shared measures:

```dax
[M scoped] = CALCULATE ( [M], tbl[col] <> "x" )
```

**`objects.subTotals`:** `rowSubtotalsPosition`, `perRowLevel`, `perColumnLevel`, and per-level `levelSubtotalEnabled` render. Custom subtotal *labels* often silently no-op — prove on the canvas. Bottom subtotals plus stepped layout insert blank group-header rows; a named-subtotal P&L layout needs a **flat layout table** (one row per display line, wrapper measures), not a hierarchy.

---

## 7. Verify DAX live BEFORE writing the measure

Run the candidate against Desktop modelling MCP and/or the warehouse. One month / one slice is not proof — check the full restatement window. Do **not** consume a single-use OAuth refresh token "to test".

---

## 8. Version / Release Notes / About parity

On a version bump, all three move together. See **`bumping-pbip-version`** and `docs/report-info-pages.md`. Attribution in notes is **the operator's name**, never an agent. Renaming a page means renaming its About heading in the same commit. `pages.json` `pageOrder` is user-owned — a rename must not reorder it.

---

## 9. Gate order (cheapest first)

**`pbir validate` from INSIDE the pack folder**, not repo root. From root, globs can pick the wrong `.Report` (or error on multiple worktrees) and still print Valid.

```bash
python3 skills/pbir-validate/scripts/validate_pbip.py "Power BI/<Report>/<Report>.pbip"
cd "Power BI/<Report>" && pbir validate "<Report>.Report" --fields --json
```

Read the header — `Validating <Report>` plus a sane page/visual count — before trusting Valid. `SCHEMA_DEGRADED` is OK.

1. JSON parses on every file you wrote.
2. `validate_pbip.py` then `pbir validate` as above.
3. CRLF sweep (§1) against each file's own convention vs HEAD.
4. **`pbip-verifier`** agent. PASS ≠ ping-pong clean.
5. Desktop eyeball / modelling MCP `COUNTROWS`. HARD STOP: do not relaunch Desktop if the operator has unsaved work.
6. `ping-pong-review` when the queue names a reviewer.

### One surface

Never write the primary pack on disk *and* TOM-create the same objects on a live Desktop session. Pick one:

- **Desktop closed:** write TMDL / `visual.json` on disk, run `validate_pbip.py`, *then* open. No modelling-MCP Create/Update against a session that is not open.
- **Desktop open on `W:\\<repo>`:** do not touch `Power BI/` on primary. Worktree only, or live MCP against that session. Disk writes while open make Desktop's "file changed" reload parse a half-written TMDL.

### `sortByColumn` circular

Desktop `PFE_XL_CALCCOLUMN_CIRCULAR_DEPENDENCIES`. Two safe patterns only:

1. **Imported + imported** — display column sorted by an M `sourceColumn` sort helper. Never a calculated column that reads the sorted column.
2. **Calculated + calculated** — display SWITCH sorted by a sibling SWITCH on the **same source columns**. Never `SWITCH ( display_col, … )` for the sort column.

---

## 10. What each gate cannot see

| Gate | Blind to |
|---|---|
| `pbir validate` | wrong labels, blank renders, filter-form semantics |
| `pbip-verifier` | anything requiring live data or a rendered canvas |
| render sweep | whether the number is *correct*; stale local model showing plausible wrong values |
| all of them | a `displayName` that says the wrong thing but resolves |

When the model has `discourageImplicitMeasures`, bind an explicit Measure for amount columns on detail tables — `pbir validate --fields` only checks the field exists.

---

## Related

- `pbir-validate` — Desktop-open + structure
- `styling-report-pages` / `spacing-report-visuals`
- `bumping-pbip-version` / `publishing-pbip` / `shipping-a-pbip-change`
- `warehouse-adapters` — where live numbers come from
- `docs/report-info-pages.md`
