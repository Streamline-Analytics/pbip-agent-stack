---
name: slimming-a-pbip-model
description: Pre-ship model slim — find and remove UNUSED COLUMNS and orphan measures from a PBIP semantic model before publishing. Detection is read-only and always runs first; the cut only happens after the operator approves the candidate list.
---

# Slimming a PBIP model (unused columns + measures)

Two halves. **Measures** → use **`gutting-unused-measures`**. **Columns** → this skill.

Run order in a ship: slim (this) → `bumping-pbip-version` → `pbip-verifier` → commit → publish.

## Hard rules

- **Detection first, cut second, operator approves in between.** Never remove in the same step as detect.
- A slim changes the published model — treat it as a release (version bump).
- **Desktop closed** before editing TMDL/M.
- **Remove = TMDL column block + M projection.** Delete the `column` block AND add/extend a `Table.RemoveColumns(prev, {"Col1",…}, MissingField.Ignore)` step at the tail of the partition M.
- **Never remove**, regardless of zero references: relationship key columns, `sortByColumn` targets, hierarchy level columns, RLS-filtered columns, calc-group columns, field-parameter table columns. The detector treats these as hard "used".

## Step 1 — detect (read-only)

```bash
python3 skills/slimming-a-pbip-model/find_unused_columns.py "Power BI/<Report>"
```

| Verdict | Meaning |
|---|---|
| `USED` | referenced by relationships / sortBy / hierarchies / RLS / qualified DAX (`Table[Col]`) / report-layer `Entity`+`Property` / another partition's M |
| `REVIEW` | zero structural refs, but bare name appears in some DAX/M/report text — human eyes required |
| `SAFE` | zero references anywhere, qualified or bare |

Only `SAFE` columns are auto-cut candidates. `REVIEW` needs per-column judgement.

**Live-model extras (optional, Desktop open):** `$SYSTEM.DISCOVER_CALC_DEPENDENCY` and storage-segment DMVs via Desktop modelling MCP. Static detection alone is sufficient to ship.

## Step 2 — present the kill-list

Table of table.column, verdict, and for REVIEW rows the matching snippet. Wait for the operator.

## Step 3 — cut

1. Branch. Desktop closed.
2. For each approved column: delete its `column` block (CRLF-safe) and append `Table.RemoveColumns`.
3. Measures half: run **`gutting-unused-measures`**.
4. Re-run the detector until dry.
5. `pbip-verifier`, version bump, ship via `shipping-a-pbip-change`.

## Gotchas

- **PBIR `queryRef` is a stale display alias** — binding truth is `field.Measure.Property` / `field.Column.Property`. The detector reads paired `(Entity, Property)` expressions AND raw strings.
- **Live bookmarks hold measures hostage.** A Property-level hit inside any bookmark is HELD until bookmarks are re-captured in Desktop.
- Never cut a "used-by-unused" measure while any referencer survives — cut leaf-first, iterate.
- Removing a calculated column frees its source columns; re-run until dry.
- Sweep `///` doc comments for removed names after the cut.
- `cultures/en-US.tmdl` dangling Q&A bindings are benign — leave them.
- Local date tables (`LocalDateTable_*`) are Desktop-managed — never touch.
