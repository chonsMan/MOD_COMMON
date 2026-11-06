---
type: module
module: engine.legend
area: app
source: MOD_PSSE\04_GUI_V1\engine\legend.py
source_sha: ecc9050ea965
updated: 2026-11-06
tags: [module, app]
---
# engine.legend

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\legend.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/legend.py)  ·  37 lines  ·  v1

> **Purpose:** Put each panel's legend in its NE or SE corner, whichever covers fewer of the panel's trace points.
>
> **Notes:** Used on every figure the GUI shows (gui/app.py plot_show) and on the PRC step figures (also saved as PNGs).
> Legends anchored outside the panel (units / overlay plots) are left where they are. Sizes come from the
> figure's own size, not the plot panel's, which only scales both corners alike.

**Imports:** nothing in the wiki
**Imported by:** [[engine.mqt.plots]], [[engine.prc.plots]], [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `corner_legends` | 16 |  |
<!-- auto:end -->

## In context

Puts each panel's legend where it hides the fewest points ([[results-and-channels]]).
