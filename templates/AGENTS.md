# Agent rules (template)

Thin starter for a PBIP / Fabric / Athena repo. Copy into the project and fill project-local paths.

## Ticket-first (optional)

Non-trivial work may carry a project ticket key in every commit. `[no-ticket]` only when the operator says so. Convention is project-local.

## PBIP gate order

1. JSON parses on every file you wrote.
2. `validate_pbip.py` on the `.pbip` (Desktop-open) — see `pbir-validate`.
3. `pbir validate --fields` from **inside** the pack folder.
4. CRLF vs each file's own convention (`editing-pbip-files`).
5. `pbip-verifier` reasoning pass.
6. Live numbers from the warehouse and/or Desktop (`warehouse-adapters`).
7. `ping-pong-review` when a second agent is available.

## Warehouse

Point at `warehouse-adapters`. Do not invent a lakehouse in a publish-only tenant. Do not commit workspace GUIDs or secrets.

## Never

- Commit `.env*`, `*.pem`, connection strings, tenant/workspace GUIDs
- Rewrite repo `definition.pbir` to `byConnection` (publish uses a temp copy)
- Consume a single-use OAuth refresh token "to test"
