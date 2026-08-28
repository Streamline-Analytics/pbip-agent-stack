---
name: publishing-pbip
description: >
  Publish a PBIP to a Power BI / Fabric tenant via the fab CLI. Use when asked to
  "publish the report", "publish to Fabric", "fab import this PBIP", or push the pack live.
  Warehouse pattern is project-local — see warehouse-adapters.
---

# Publishing a PBIP (`fab`)

Use an **isolated Entra / CLI profile per tenant** so a publish login does not overwrite another tenant's `fab` / `az` session. Default CLI stays on whatever tenant the operator already uses for day-to-day work.

Warehouse pattern: see **`warehouse-adapters`**. Never `fab mkdir` a lakehouse or warehouse in a tenant that is publish-only.

## Before publishing

1. Version bumped if this is a release → **`bumping-pbip-version`**.
2. Structural gate green → **`pbir-validate`**.
3. Repo tip committed + pushed so the artifact matches a SHA.
4. Workspace IDs and item names live in a **private** operator doc — never commit GUIDs. Confirm with `fab ls "<Workspace>.Workspace"` / `fab get "…Workspace/….SemanticModel" -q id` before import. `fab import` to a name that does not exist **silently creates a duplicate**. Import to the exact listed item names (or whatever `fab ls` shows — do not guess). Prefer a named shared workspace over **My workspace**.

## Deploy order

```bash
# 1) Model first
fab import "<Workspace>.Workspace/<Report>.SemanticModel" \
  -i "Power BI/<Report>/<Report>.SemanticModel" -f

MODEL=$(fab get "<Workspace>.Workspace/<Report>.SemanticModel" -q id 2>&1 \
  | grep -Eo '[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}' | head -1)

# 2) Report from TEMP copy with byConnection (never rewrite repo definition.pbir)
TMP=$(mktemp -d /tmp/pbip-pub.XXXXXX)
cp -R "Power BI/<Report>/<Report>.Report" "$TMP/<Report>.Report"
# Write definition.pbir: schema 2.0.0 + byConnection semanticModelId=$MODEL
fab import "<Workspace>.Workspace/<Report>.Report" \
  -i "$TMP/<Report>.Report" -f
rm -rf "$TMP"

# 3) Full refresh when the Service model has a live warehouse DSN
# fab api -A powerbi "groups/<ws-id>/datasets/$MODEL/refreshes" -X post -i '{"type":"Full"}'
```

Repo `definition.pbir` stays **`byPath`** so Desktop keeps opening the local model. The Service copy is the thin/`byConnection` rewrite on the temp dir.

## Refresh

When Service Full refresh is on (live DSN import): 202 = accepted. Poll until Completed/Failed, then **exit**. After Completed: `executeQueries` the Version measure + the brief's headline numbers. Cross-check the warehouse if a figure looks off. Standing invariants are project-local (example shape only: "trial balance sums to 0 per period" — do not invent a table name).

Do **not** `POST …/refreshes` if the pack is still on `CsvFolder` only.

## Do not

- Create or import into a lakehouse / warehouse in a publish-only tenant.
- Use the wrong tenant's `fab` profile.
- Consume a single-use OAuth refresh token to "test" a publish.
- Rewrite `definition.pbir` in git to `byConnection`.
- Commit workspace / dataset GUIDs.

Ticket close-out is **`shipping-a-pbip-change`**.
