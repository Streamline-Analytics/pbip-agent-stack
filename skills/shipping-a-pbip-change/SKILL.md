---
name: shipping-a-pbip-change
description: >
  End-to-end release of a PBIP change — version bump, pbir-validate + pbip-verifier,
  commit/push, publish via fab, refresh, live-verify. Use after the pack is built and
  the operator has eyeballed it, when asked to "ship it", "publish and commit", or
  "release this report".
---

# Shipping a PBIP change end-to-end

Spine after a PBIP edit is built and the operator has eyeballed it. Do steps in order.

| Step | Skill / doc |
|------|-------------|
| Version + About + Release | **`bumping-pbip-version`** + `docs/report-info-pages.md` |
| Structural gate | **`pbir-validate`** + **`pbip-verifier`** |
| Adversarial gate | **`ping-pong-review`** — clean verdict before publish |
| Publish + refresh | **`publishing-pbip`** (warehouse pattern: **`warehouse-adapters`**) |
| Ticket | Optional project-local comment with evidence. Never invent hours. |

## 0. Pre-flight

- Commit-message convention is **project-local** (ticket key or `[no-ticket]`).
- If Desktop has `W:\\<repo>` open, ship from the **worktree** the operator eyeballed, not from a stubbed primary save.
- Desktop **closed** (or on a different path) before agent rewrites `.Report` / TMDL.
- Ping-pong: review file first line `ROUND N VERDICT: clean` on the **current** tip.

## 1. Version → `bumping-pbip-version`

## 2. Verify → `pbir-validate` + `pbip-verifier`

Expect `validate_pbip.py` exit 0 or warnings-only, `pbir validate` Valid (`SCHEMA_DEGRADED` OK), verifier PASS. Verifier PASS ≠ ping-pong clean.

## 3. Commit + push

```bash
git add -A "Power BI/<Report>/"   # not -u alone — Desktop adds folders
git commit -m "<ticket-or-tag> <Report>: <summary>, vX.Y"
git push -u origin HEAD
```

## 4–5. Publish + refresh → `publishing-pbip`

Live-check Version + headline measures from the brief against the warehouse and/or the published dataset. Not only Version.

## 6. Ticket (optional)

State-of-play comment with evidence (PR, SHA, workspace name, Version live). Hours: ask the operator in chat — never invent, never put hours on the ticket.

## 7. Merge hygiene

Flip this wave ACTIVE → SHIPPED in `REVIEW-QUEUE.md` **in the product PR**. After merge lands, prune **this wave's** worktrees only.
