# Leak policy

This plugin is public. Treat every file as if a competitor will read it.

## Never commit

- Client or engagement names
- Tenant, workspace, dataset, or capacity GUIDs
- Connection strings, DSN names tied to a client account, Key Vault names
- Absolute paths to private checkouts
- Financial anecdotes (dollar figures, FY board totals) from live packs
- Ticket-key prefixes from private Jira boards
- Brand hex palettes harvested from a client pack
- Live measure / table / view names from a production model

## Placeholders

Use `<Report>`, `<Workspace>`, `W:\\<repo>\\tmp\\pbi-csv`, `fab`, "the operator", "Desktop modelling MCP", "the warehouse".

## Allowed

Streamline Analytics (author), Power BI, Fabric, Athena, PBIP, TMDL, pstack, poteto, Cursor, Grok, Composer, Claude (as a model family for DAX), Microsoft, Amazon.

## Gate

```bash
bash scripts/leak-scan.sh
```

Must print `CLEAN`. CI enforces the same on every push/PR.
