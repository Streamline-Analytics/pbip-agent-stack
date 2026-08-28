---
name: gutting-unused-measures
description: Safely remove unused / orphan measures from a PBIP semantic model. Use when asked to "gut the unused measures", "remove orphan/dead measures", "clean up the model's measures", or after a page rebuild leaves families of measures with no consumers.
---

# Gutting unused measures from a PBIP model

Remove measures no page or other measure uses, WITHOUT breaking the report. The safe rule: **only remove a measure whose name appears nowhere else**, and prove it with a raw string search, not a structured reachability analysis.

## Why NOT a reachability graph

A graph built from `field.Measure.Property` bindings looks precise but has failure modes that silently break the report:

- **False positives** (flags a *used* measure as orphan): it misses measure references in **conditional formatting / colour scales**, `sortDefinition`, and selector `objects` — these use a different JSON shape than data-field bindings.
- It also ignores `queryRef` aliases (which keep old names present after a measure-swap).

A measure with **zero raw references** cannot create a dangling reference when removed — that is the only test that is safe by construction.

## Method

Run from the PBIP root (the folder containing `*.SemanticModel` and `*.Report`).

1. **Extract measure names** from the measures TMDL — match `^\tmeasure ('quoted name'|bareword) =`. Allow `%`, `-`, `&`, spaces in names (a `[A-Za-z0-9_ ]` regex undercounts).
2. **Zero-reference test.** For each measure name `N`, count occurrences of `"N"` (JSON binding / alias) **and** `[N]` (DAX) across every `*.Report/definition/**/*.json` and every `*.SemanticModel/.../*.tmdl`. A measure's own `measure 'N' =` definition uses neither form, so it doesn't self-count. `N` is an orphan iff the total is **0**.
3. **Iterate.** After removing a batch, re-run — a measure referenced only by a just-removed measure becomes a new orphan. Repeat until dry. Each pass still only removes 0-ref measures.
4. **Splice, don't reflow.** Remove whole `measure … =` blocks by string-splicing the file in **binary** (`rb`/`wb`), splitting on `(?=^\tmeasure\s)` with `re.M`. Semantic-model TMDL is **CRLF** — never `json.dump`/text-reflow it.

## Traps (measures the raw test will KEEP — by design)

- **Stale `queryRef` aliases**: after a measure-swap the visual keeps the old alias. Clean dead aliases off rebuilt visuals first, then re-run.
- **`cultures/en-US.tmdl`** Q&A `linguisticMetadata` names measures via `"ConceptualProperty"`. Power BI prunes orphaned synonyms on the next Desktop save — leave it.

## Verify (mandatory before commit)

- Confirm **0 dangling**: none of the removed names appear as `[name]`/`"name"` in the final tree.
- Dispatch **`pbip-verifier`**.
- Run `pbir validate <Report>.Report --fields` from inside the pack.

The operator approves the cut list before any removal.
