---
name: ping-pong-review
description: >
  Autonomous adversarial build↔review loop between a builder and a reviewer using git
  commits as the baton, until a clean verdict — then ship. Build-type agnostic: apps,
  PBIP, SQL loaders, docs. Use when asked to set up ping-pong, loop until clean, or
  run an adversarial review before merge.
---

# Ping-pong review

Two roles. Write who builds and who reviews into `.claude/scratchpads/REVIEW-QUEUE.md` (or equivalent) in plain English so nobody guesses. **Deadlock: builder decides.**

| Role | Duties | Commits |
|---|---|---|
| **Builder** | Code, tests, PR, reconcile every finding, merge on clean, live-verify | product + `reconcile(<wave>)` |
| **Reviewer** | Pull tip, run gate fresh, findings file, **never product code** | **only** the review file with `review(<wave>)` |

## Commit protocol (the baton)

1. **Reviewer, round N:** pull tip → run gate fresh → write `<date>-<wave>-review.md` with **first line** `ROUND N VERDICT: clean` or `ROUND N VERDICT: findings`. Commit **only that file** as `review(<wave>) round N: <recap>`.
2. **Builder:** on `review(<wave>)`, reconcile every finding → re-verify → append “Reconcile round N” → commit `reconcile(<wave>)` (may include product fixes).
3. Loop until clean → builder ships (project adapter).

Rules: never product code in a **review** commit; never trust a prior round’s gate numbers; confirm each round by a new `review(<wave>)` commit — never by exit code or elapsed time.

Subject lines should carry the project’s ticket key (or `[no-ticket]`) if the repo enforces one.

## Setup (before round 1)

1. Build on a feature branch; open PR.
2. **Brief** — claim list, review focus, deliberate leftovers, **explicit gate commands**.
3. **Queue** — branch, PR, brief/review paths, who builds/reviews, worktree paths, deadlock rule.
4. Kick off the reviewer (headless CLI or Cursor Task — project-local). Reviewer works in a **detached worktree** (`/tmp/<repo>-review-<wave>`), never the operator’s primary checkout.
5. **Reset the reviewer worktree between rounds** (`git reset --hard` + clean). A dirty tree from a prior gate regenerating tracked artifacts will abort the next `git checkout --detach` and silently skip the round.

## Fresh verify every round

Re-run the queue’s Gate list from scratch. For PBIP packs that usually means:

1. `validate_pbip.py` + `pbir validate` from inside the pack (`pbir-validate`).
2. `pbip-verifier` reasoning pass.
3. Targeted live checks named in the brief.

`pbip-verifier` PASS ≠ adversarial clean — only a `review(<wave>)` commit with `VERDICT: clean` carries the verdict.

## Ship hygiene

Flip the queue entry ACTIVE → SHIPPED in the product PR. After merge lands, prune **this wave’s** worktrees only.
