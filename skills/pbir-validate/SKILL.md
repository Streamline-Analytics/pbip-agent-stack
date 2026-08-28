---
name: pbir-validate
description: >
  Validate a PBIP so Desktop can open it and the pack is structurally sound.
  Use after any visual.json / TMDL / page / definition.pbir edit, before a
  Desktop open, before commit, or when asked to "pbir validate", "will Desktop
  open", or "validate the PBIP". Covers pbir validate flags, validate_pbip.py,
  and warehouse-adapter pointers.
---

# Validate a PBIP (Desktop-open + structure)

Two tools, then a reasoning pass. `pbir validate` alone is **not** enough to know Desktop will open.

| Layer | What it catches | What it misses |
|---|---|---|
| **`validate_pbip.py`** | Missing `.pbip` / `.platform`, broken `byPath`, missing theme files, orphan page folders, page names Desktop silently ignores, TMDL vs TMSL clash, M-expression colliding with a table name, `compatibilityLevel` < 1606, `culture` not `en-US`, measure vs column name on the same table, `CsvFolder` not a Windows absolute path, `dataType:` / measure `formatString` at 1-tab indent | Field bindings, labels, rendered blanks |
| **`pbir validate`** | JSON, PBIR schema, structure; `--fields` = measure/column exist; `--qa` = overlap/overflow heuristics | The Desktop frowns above; wrong `displayName`; blank canvas; warehouse numbers |
| **`pbip-verifier`** | Dangling refs after rename, TMDL 3-tab strings, Version ↔ Notes ↔ About | Live data, rendered canvas |

Warehouse pattern: see **`warehouse-adapters`**. Do not invent a lakehouse in a publish-only tenant.

## 0. Cwd

**`pbir validate` from INSIDE the pack folder**, not repo root.

```bash
cd "Power BI/<Report>"
pbir validate "<Report>.Report" --fields --json
```

Read the header: `Validating <Report>` plus a sane page/visual count. `SCHEMA_DEGRADED` is OK. `SCHEMA_UNSUPPORTED` on `.pbi/localSettings.json` is per-user runtime — ignore `.pbi/` or pass `--allow-download-schemas`.

`validate_pbip.py` takes a path. Its `pbir validate` child runs from inside the pack with `--fields`.

## 1. Project gate — will Desktop open?

```bash
python3 skills/pbir-validate/scripts/validate_pbip.py \
  "Power BI/<Report>/<Report>.pbip"
```

Exit `0` clean, `1` warnings only, `2` errors (Desktop likely will not load).

Load-bearing checks that `pbir validate` does **not** do:

- **`datasetReference.byPath`** resolves to the sibling `.SemanticModel`. Do not commit `byConnection` in the repo (publish-only, on a temp copy — see **`publishing-pbip`**).
- **Theme files on disk** under `StaticResources/`.
- **Page folder names** match `^[\w-]+$`. Spaces/dots/punctuation are **silently ignored**.
- **`pages.json` `pageOrder`** lists every page folder; no orphans.
- **M expression vs table name** collision → Desktop fatal `duplicate member`.
- **`compatibilityLevel` ≥ 1606.**
- **`model.tmdl` `culture: en-US`.** `sourceQueryCulture` may stay local.
- **Measure vs column name on the same table (case-insensitive).** Prefer measures on a disconnected `_Measures` table.
- **`CsvFolder` is a Windows absolute path** (`W:\\<repo>\\tmp\\pbi-csv`). A Mac `/Users/...` path fails Load.
- **Column `dataType` at 2 tabs.** Gate code `tmdl_datatype_table_indent`.
- **Measure `formatString` / `displayFolder` at 2 tabs.** Gate code `tmdl_measure_property_table_indent`. Table `lineageTag` stays 1 tab.

`--no-pbir-cli` for project checks only. `--json` for machine parse. `--fix` only scaffolds `.gitignore` — do not invent product files.

`--selftest` exercises the Desktop-open regressions:

```bash
python3 skills/pbir-validate/scripts/validate_pbip.py --selftest
```

## 2. `pbir validate` flags

```text
(no flags)   structure + schema
--fields     every bound field exists in the model
--qa         overlap / overflow / hidden / filter / layout heuristics
--semantic   visualType + objects vs core catalog (advisory)
--all        structure + schema + fields + QA + semantic
--strict     promote field/QA/semantic warnings to errors
--json       machine-readable
```

Iterate with `--fields`. Final confidence: `--all --json`. Prefer fixing the cause over `--skip` / `--rawdog`.

Header-strip slicers sitting on the title bar are often **designed** `VISUAL_OVERLAP` (see `styling-report-pages`). Do not "fix" those.

Install if missing: `uv tool install pbir-cli`.

## 3. Desktop open on a Windows machine

Windows Desktop machine mapping the repo as `W:\\<repo>`.

- If the operator already has **that path** open, **do not edit `Power BI/` on primary** and **do not tell them to save** a stubbed session. Build in a worktree.
- **One surface.** Desktop closed → disk + `validate_pbip.py`, then open. Desktop open on `W:\\` → no disk writes to that pack.
- Open the `.pbip` file, not a lone `.Report` folder.
- Import source is project-local (warehouse DSN or CSV drop under `tmp/pbi-csv/`). See **`warehouse-adapters`**.
- After open: `COUNTROWS` a fact via Desktop modelling MCP. Empty tables after a new import look like a valid blank page.
- HARD STOP: do not relaunch Desktop if the operator has unsaved work.
- `pbir desktop *` is Windows-only. From macOS, use the modelling MCP.

## 4. Gate order

1. JSON parses on every file you wrote.
2. **`validate_pbip.py`** on the `.pbip`.
3. **`pbir validate --fields`** from inside the pack. Before ship: `--all`.
4. CRLF vs each file's own convention (`editing-pbip-files` §1).
5. **`pbip-verifier`**. PASS ≠ ping-pong clean.
6. Live numbers from the warehouse and/or Desktop DAX — not from inventing a lakehouse.
7. `ping-pong-review` when the queue names a reviewer.

## 5. What Valid does not mean

| Gate said OK | Still broken |
|---|---|
| `pbir validate` | Missing theme, illegal page slug, M/table clash, compat 1604, culture not en-US |
| `--fields` | `displayName` still shows the old label; `queryRef` is a stale alias |
| `pbip-verifier` | Warehouse figure is wrong; canvas is blank |
| Desktop opened | Stale `cache.abf` / unrefreshed import showing plausible wrong numbers |

## Related

- `editing-pbip-files` — CRLF, Property vs queryRef, TMDL 3-tab
- `pbip-verifier` — reasoning layer before commit
- `publishing-pbip` / `shipping-a-pbip-change`
- `warehouse-adapters`
