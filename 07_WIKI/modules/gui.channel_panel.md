---
type: module
module: gui.channel_panel
area: app
source: MOD_PSSE\04_GUI_V1\gui\channel_panel.py
source_sha: be056840b4d1
updated: 2026-11-06
tags: [module, app]
---
# gui.channel_panel

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\channel_panel.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/channel_panel.py)  ·  141 lines  ·  v1 (copied from the PSLF GUI, 04_GUI_V3)

> **Purpose:** Browse every channel collected for a run and plot any selection of them
>
> **Notes:** Two groups:
> Standard          results.csv  (POC + every online unit, scaled to p.u. / MW / MVAr / Hz)
> All PSS(R)E channels channels.csv (everything recorded, raw PSS(R)E units, described by channels.json)

**Imports:** [[gui.theme]], [[mod_runner.gui.runs_panel]], [[mod_runner.plotting.plots]]
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `ChannelPanel` | 25 |  |
<!-- auto:end -->

## In context

Channels tab ([[results-and-channels]]).
