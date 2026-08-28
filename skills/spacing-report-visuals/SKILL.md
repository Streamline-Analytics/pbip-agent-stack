---
name: spacing-report-visuals
description: >
  Normalise PBIP visual layout to uniform Npx gaps — preserve each visual's
  proportions, snap gaps, anchor under the title band. Not a grid-snap and not
  an equal-cell stretch. Use when asked to fix spacing, space visuals 10px
  apart, tidy/align layout, or after adding pages.
---

# Spacing report visuals to uniform gaps

## Do NOT

1. **Do NOT `pbir visuals snap --grid`.** It rounds each visual independently, so aligned edges drift apart.
2. **Do NOT force equal cells** (`colW = canvas/N`). Wide matrices stay wide; KPI strips stay short.

## The right approach — preserve proportions, snap gaps to Npx

`grid_engine.py` (this folder) implements this. Run from the report's `definition/pages/`. It flags irregular pages as NEEDS-MANUAL rather than mangling them.

1. **Header band stays fixed.** Header = short visuals at the top: `y < HEADER_Y(67) AND h < HEADER_MAXH(100)`. The `h < 100` test is load-bearing. Content starts at `headerBottom + GAP`.
2. Cluster content into columns (left edge) and rows (top edge), ~40px tolerance.
3. Col/row sizes from single-cell visuals (keeps the KPI row short, the matrix wide).
4. Gentle scale-to-fit only if `0.80 ≤ factor ≤ 1.25`. Same factor across all cols / all rows.
5. Position: `colX[0]=MARGIN`, then `+ colW + GAP`; `rowY[0]=headerBottom+GAP`.
6. Preserve spans.

Constants: `CANVAS_W=1920, CANVAS_H=1080, GAP=10, MARGIN=10, HEADER_Y=67, HEADER_MAXH=100, CTRL_MAX=120, SCALE_MIN=0.80, SCALE_MAX=1.25`.

When the header band carries **dropdown slicers**, use **20px** (not 10) between header and first content — hover icons otherwise cover the dropdown.

## Exclusions

- Control toggles (`w<120 && h<120`): **never move**.
- `aiNarratives` overlays: reposition including hidden ones, or omit Copilot from the pack.
- Bookmark-toggled overlap is intentional.
- Stray visuals behind the title: leave them.

Edit `position.{x,y,width,height}` only; preserve `z`/`tabOrder`. Always `pbir validate` after.

## Rollback (BEFORE editing)

1. Commit a checkpoint of the report.
2. `pbir backup "<Report>"`.
3. **Desktop CLOSED** while you edit on-disk. If Desktop has `W:\\<repo>` open, work in a **worktree**, never primary. Do not tell the operator to save a stubbed session.

Validate ≠ looks right. Eyeball is mandatory.
