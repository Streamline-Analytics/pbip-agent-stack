# Report Information pages (generic template)

Every PBIP that ships a visible change should keep three things in sync on a version bump:

1. **`Version` measure** in the measures TMDL
2. **Release Information** textbox — newest entry on top; attribution is **the operator's name**, never an agent
3. **About This Report** textbox — section headings must match the **non-hidden** page `displayName`s exactly (exclude `"visibility": "HiddenInViewMode"`)

## Per-report private doc

Keep the real page list, textbox visual IDs, and file paths in a **private** operator doc inside the client repo — not in this plugin. This file is the shape only.

Suggested private checklist:

```
Report: <Report>
Version measure: <table / measure path>
Release notes textbox: <page / visual id>
About textbox: <page / visual id>
Non-hidden pages (displayName):
  - …
```

## On every version bump

1. Set `Version` = new number.
2. Prepend Release Notes entry (bind-check any page claims — `editing-pbip-files` §2).
3. Diff About section headings vs non-hidden pages.
4. Update KPI / measure docs if measures changed.
5. Run **`pbir-validate`**.

Renaming a page means renaming its About heading in the same commit. Do not reorder `pages.json` `pageOrder` on a rename.
