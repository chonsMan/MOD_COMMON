---
type: module
module: gui.step_panel
area: app
source: MOD_PSSE\04_GUI_V1\gui\step_panel.py
source_sha: e6fc44011460
updated: 2026-11-06
tags: [module, app]
---
# gui.step_panel

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\step_panel.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/step_panel.py)  ·  176 lines  ·  v1 (from gui/prc_panel.py)

> **Purpose:** A suite tab (PRC, MQT): the steps of one suite run with status, time and notes. Picking a step shows it like
> any other run (plot, units, channels).
>
> **Notes:** Status comes from each step folder's meta.json, so the list fills in while the run is going; skipped steps
> and their reasons come from the suite's summary JSON, written when the run ends. A suite gives its steps
> (steps) and a note per finished step (note); gui/prc_panel.py and gui/mqt_panel.py.

**Imports:** [[gui.theme]]
**Imported by:** [[gui.mqt_panel]], [[gui.prc_panel]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `read_json` | 20 |  |
| def | `trip_note` | 28 | "  relay trip at 10.3 s (unit)" or "" (trip: the step's prc_trip / mqt_trip). |
| class | `StepPanel` | 36 |  |
<!-- auto:end -->

## In context

Shared suite tab list for PRC and MQT ([[prc-029-1]], [[mqt]], [[trip-detection]]).
