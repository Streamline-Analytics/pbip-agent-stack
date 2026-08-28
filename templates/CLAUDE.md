# Project rules (template)

Thin starter. Prefer `AGENTS.md` for the shared agent contract; keep this file for Claude Code / checkout-local notes if needed.

## PBIP

Follow the skills from **pbip-agent-stack**: `editing-pbip-files`, `pbir-validate`, `pbip-verifier`, `shipping-a-pbip-change`.

`pbir validate` from inside the pack. Attribution in Release Notes is the operator's name.

## Warehouse

See `warehouse-adapters`. Live numbers from the real source — Fabric lakehouse in-tenant, or external warehouse with Fabric as publish-only.

## Ping-pong

Non-trivial ships go through `ping-pong-review`. Roles in `REVIEW-QUEUE.md`. Deadlock: builder decides.

## Secrets

Never commit secrets, GUIDs, or private operator docs that name workspaces.
