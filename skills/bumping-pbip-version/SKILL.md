---
name: bumping-pbip-version
description: Bump a PBIP version — Version measure, Release Notes (newest on top), About This Report sections, then validate. Use when shipping a visible pack change or when asked to bump the version / add a release note.
---

# Bumping a PBIP version

Locations: **`docs/report-info-pages.md`** (generic template — keep the operator's private page list out of git). Attribution in notes is **the operator's name**, never an agent.

## Checklist

```
- [ ] 1. Version measure = the new version number
- [ ] 2. Release Information textbox: new entry on TOP
- [ ] 3. About This Report: sections == non-hidden pages exactly
- [ ] 4. KPI / measure docs updated if measures changed
- [ ] 5. pbir-validate (validate_pbip.py + pbir validate --fields) + JSON parses + CRLF
```

## Rules that cost a review round

- **Bind-check before a notes bullet claims a page moved.** `queryRef` is a stale alias; truth is `field.Measure.Property` (`editing-pbip-files` §2). Unbound repairs are insurance, not number-movers.
- **Any figure comes from the warehouse or Desktop DAX**, not from reading the DAX text.
- **"No figure on any page changes" is a valid note.**
- Renaming a page means renaming its About heading in the same commit.
- `pages.json` `pageOrder` is user-owned — do not reorder on a rename.
