---
type: module
module: gui.mqt_panel
area: app
source: MOD_PSSE\04_GUI_V1\gui\mqt_panel.py
source_sha: e163aedac112
updated: 2026-11-06
tags: [module, app]
---
# gui.mqt_panel

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\mqt_panel.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/mqt_panel.py)  ·  73 lines  ·  v1

> **Purpose:** MQT tab: the steps of one MQT run (`NN_<test` id>, in the region's order) with status, time and notes. Picking
> a step shows it like any other run (plot, units, channels).
>
> **Notes:** The list itself is gui/step_panel.py (shared with the PRC tab); skipped steps and their reasons come from
> mqt_summary.json. A step that ran a profile edited in the MQT Profiles window says so. Plan:
> `06_MARKDOWN\completed\MQT_Tests_Plan.md` section 5.2.

**Imports:** [[engine.mqt.match]], [[engine.mqt.plan]], [[gui.step_panel]]
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `MqtPanel` | 15 |  |
<!-- auto:end -->

## In context

MQT tab notes per step, e.g. kept case / SE shared ([[mqt-kept-cases]]).
