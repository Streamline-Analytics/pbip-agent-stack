# Pairing with pstack

**pstack** is a separate, already-public Cursor plugin. This repo does **not** vendor its skills.

## Install

```bash
/add-plugin pstack
```

Then run `/setup-pstack` and choose the models you actually have. See the [Cursor plugins](https://github.com/cursor/plugins) tree for the pstack folder.

## How they compose

| Concern | Use |
|---|---|
| App / code rigor, playbooks, multi-agent panels | **pstack** — `/poteto-mode` |
| PBIP `visual.json` / TMDL / `fab` / warehouse publish | **This plugin** (`pbip-agent-stack`) |

For a Power BI pack change: keep pstack for orchestration and adversarial habits if you want them; load this stack’s skills when the files are PBIP / Fabric / Athena.

## Example model mapping

See [`rules/pstack-models.example.mdc`](../rules/pstack-models.example.mdc). It uses public Cursor slugs only. Run `/setup-pstack` to overwrite with whatever you actually have — do not treat the example as mandatory.
