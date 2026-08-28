---
name: warehouse-adapters
description: >
  Two warehouse patterns for PBIP work — Fabric lakehouse/warehouse as the model
  source in the same tenant, vs an external warehouse (Athena / Snowflake / SQL)
  with Fabric/Power BI as publish-only. Use when choosing where live numbers come
  from, before publish, or when an agent reaches for fab mkdir.
---

# Warehouse adapters

PBIP skills assume one of two patterns. Name neither a client nor a specific account — pick the pattern that matches the engagement.

## Pattern 1 — Fabric is the source

The semantic model reads a Fabric lakehouse / warehouse **in the same tenant**. Live numbers come from Fabric SQL / `executeQueries` against the published dataset. `fab` may manage lakehouse objects as part of the data platform.

## Pattern 2 — External warehouse; Fabric is publish-only

An external warehouse (Athena, Snowflake, SQL Server, …) is the source of truth. Power BI / Fabric is the **publish target only**.

- Never `fab mkdir` a lakehouse or warehouse there as a store for this pack.
- Live numbers come from the warehouse query tool or Desktop DAX — not from inventing a lakehouse and querying it.
- Desktop import may use a project DSN or a CSV drop under `tmp/pbi-csv/` while the DSN is broken. Prefer the DSN for Service refresh.
- Do **not** consume a single-use OAuth refresh token "to test" (tokens rotate; a stray local exchange strands production).

## Standing invariants

Project-local. Example shape only (do not treat as a real object name): "trial balance sums to 0 per period." Encode the real invariant in the private operator brief, not in this plugin.

## Related

- `publishing-pbip` — model import + temp `byConnection` report
- `pbir-validate` — Desktop-open; CsvFolder Windows absolute path
- `editing-pbip-files` — live-verify DAX before writing
