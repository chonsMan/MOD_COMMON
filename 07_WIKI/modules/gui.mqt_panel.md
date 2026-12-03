---
type: module
module: gui.mqt_panel
area: app
source: MOD_PSSE\04_GUI_V1\gui\mqt_panel.py
source_sha: dc8a677ba25f
updated: 2026-12-04
tags: [module, app]
---
# gui.mqt_panel

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\mqt_panel.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/mqt_panel.py)  ·  123 lines  ·  v1

> **Purpose:** MQT tab: the steps of one MQT run (`NN_<test` id>, in the region's order) with status, time and notes. Picking
> a step shows it like any other run (plot, units, channels).
>
> **Notes:** The list itself is gui/step_panel.py (shared with the PRC tab); skipped steps and their reasons come from
> mqt_summary.json. A step that ran a profile edited in the MQT Profiles window says so. Plan:
> `06_MARKDOWN\completed\MQT_Tests_Plan.md` section 5.2. Each test's note names the case it ran on (MISO: its
> own, engine/mqt/case_store.py).
> The tab itself is MqtTab: a Steps | Report switch (engineer, 2026-12-02, as the PSLF app) over the step list
> or a Report view, which is the MOD tab's panel (mod_runner/gui/report_panel.py), its own copy with its own
> files, the same tools. Without MOD in the build (no report tools) the tab is the step list only.

**Imports:** [[engine.mqt.match]], [[engine.mqt.plan]], [[gui.step_panel]], [[mod_runner.gui.report_panel]]
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `MqtPanel` | 24 |  |
| class | `MqtTab` | 89 | The MQT tab: a Steps / Report switch over the run's steps (MqtPanel, .steps) or the report tools (ReportPanel, |
<!-- auto:end -->

## In context

MQT tab notes per step: the loaded case (`00_case`, [[engine.mqt.match]] `describe`), each built case (`00_se*`, its SAVs and flat run, [[engine.mqt.case_store]]) and each test's case and point. An older run with `00_case_<op id>` folders ([[mqt-kept-cases]]) is still listed with its built cases.
