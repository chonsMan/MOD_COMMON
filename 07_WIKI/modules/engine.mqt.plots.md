---
type: module
module: engine.mqt.plots
area: app
source: MOD_PSSE\04_GUI_V1\engine\mqt\plots.py
source_sha: 64131e2aedd4
updated: 2026-11-06
tags: [module, app]
---
# engine.mqt.plots

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\mqt\plots.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/mqt/plots.py)  ·  51 lines  ·  v1

> **Purpose:** MQT test step figure: POC V/Q/P/f (flat, fault, voltage playback), f/P/Q/V (frequency playback) or P/Q/V/f
> (Pref, with the Pref profile on the P panel), the fault shaded, SCR steps marked, and the trip marker.
>
> **Notes:** Plan: `06_MARKDOWN\completed\MQT_Tests_Plan.md` section 5.2. Drawn as the PRC step figure (engine/prc/plots.py, whose
> panels and trip rules it uses). The played profile isn't drawn (it is at the slack, not the POC).

**Imports:** [[engine.legend]], [[engine.prc.plots]], [[mod_runner.plotting.plots]]
**Imported by:** [[engine.run_test]], [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `step_figure` | 17 | The step's four-panel figure. No title (as every app plot). |
<!-- auto:end -->

## In context

MQT step figure; panels and trip rules from [[engine.prc.plots]] ([[trip-detection]]).
