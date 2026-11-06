---
type: module
module: gui.prc_panel
area: app
source: MOD_PSSE\04_GUI_V1\gui\prc_panel.py
source_sha: fe12ccb3a1d2
updated: 2026-11-06
tags: [module, app]
---
# gui.prc_panel

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\prc_panel.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/prc_panel.py)  ·  62 lines  ·  v1

> **Purpose:** PRC tab: the steps of one PRC-029-1 run (00_base ... 08_lfrt) with status, time and notes. Picking a step
> shows it like any other run (plot, units, channels).
>
> **Notes:** The list itself is gui/step_panel.py (shared with the MQT tab); skipped steps and their reasons come from
> prc_summary.json. Plan: `06_MARKDOWN\PRC029_Tests_Plan.md` section 7.

**Imports:** [[engine.prc.suite]], [[gui.step_panel]]
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `is_prc_run` | 20 |  |
| class | `PrcPanel` | 24 |  |
<!-- auto:end -->

## In context

PRC tab ([[prc-029-1]]).
