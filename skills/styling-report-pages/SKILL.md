---
name: styling-report-pages
description: >
  Apply a pack's house style (header strip, card chrome, page background) to a
  NEW or rebuilt report page so it matches pages already shipped. Harvest first —
  never guess, never copy another pack's colours. Layout/spacing is
  spacing-report-visuals.
---

# Styling report pages to the house style

A page from `pbir add` comes out white and unstyled. Harvest an existing page in **this** pack, then match it. **Never copy another pack's colours.** Do not publish a hex palette in a shared skill — read the target report.

## Rule 0 — harvest, never guess

Style lives in the pages' JSON, not the theme file alone. Before styling, read one exemplar:

```bash
python3 -c "
import json
d=json.load(open('Power BI/<Report>/<Report>.Report/definition/pages/<Page>/visuals/<visual>/visual.json'))
print(json.dumps(d['visual'].get('visualContainerObjects',{}), indent=1))"
```

Page background: `definition/pages/<Page>/page.json` → `objects.background`.

Typical canvas: **1920×1080**.

## What to harvest

From the exemplar page, capture at least:

1. **Page background** colour + transparency
2. **Header strip** — full-width textbox position (often `(0,0,1920,64)`), background, title text colour/size, `title.show` / `visualHeader.show`
3. **One card** — fill, border colour/radius, title bar fill + font

Slicers that sit **on** the header strip with `background.show=false` often produce designed `VISUAL_OVERLAP` warnings — do not "fix" those.

## Applying with pbir

```bash
P="Power BI/<Report>/<Report>.Report/<New Page>.Page"

pbir rm "$P/Title.Visual" -f
pbir cp "<Report>.Report/<Exemplar>.Page/Title.Visual" "$P/Title.Visual"
pbir set "$P/Title.Visual.position.x" --value 0    # then y=0, width=1920, height=64

# Then match card / content chrome to the harvested hex values from THIS pack
pbir visuals background "$P/card_x.Visual" --show --color "<fill>"
pbir visuals border     "$P/card_x.Visual" --show --color "<border>" --radius <r>
```

## Two pbir gaps (surgical JSON, then validate)

1. **Textbox body text.** After `pbir cp`, swap only the text-run value with a `count()==1` assert. CRLF — see `editing-pbip-files` §1.
2. **Page canvas colour.** `pbir pages background` is image-only. Copy the exemplar `page.json` `objects` block, then set the harvested hex.

## Order for a whole new page

1. `pbir add page`, rename folder + restore `displayName`.
2. Bind visuals/filters first (`editing-pbip-files` §2 — `Property` + `displayName`).
3. Style per this skill (harvested tokens only).
4. Layout: uniform gaps under the header strip — `spacing-report-visuals`.
5. `pbir validate` from inside `Power BI/<Report>`. Then the operator eyeballs on Desktop.
