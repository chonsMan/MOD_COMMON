---
type: module
module: gui.mqt_case_window
area: app
source: MOD_PSSE\04_GUI_V1\gui\mqt_case_window.py
source_sha: a03fee69277c
updated: 2026-12-02
tags: [module, app]
---
# gui.mqt_case_window

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\mqt_case_window.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/mqt_case_window.py)  ·  115 lines  ·  v1

> **Purpose:** The MQT Build Cases window (engineer, 2026-11-07 / -08; MQT v2 plan section 13): the plant values the MISO
> cases are built with, which live here and not on the form: MFO (MW; Pmax = MFO, Pmin = -MFO for storage),
> X/R (5), SCR X (the SCR of the rows set to X; default 1000), SCR at (the slack's ZSORCE or the line at the
> slack, settings.SCR_AT; also every region's SCR test), Qmax (+32.87 % of the MFO) and Qmin (-32.87 % for a
> storage plant, 0 otherwise; the form's Resource type), all editable; the ticked tests' cases, found or
> missing; and Overwrite (build the found ones again too). OK = the Build Cases run (engine/mqt/runner.build).
>
> **Notes:** Qmax / Qmin follow the MFO and plant as they're changed (engine/mqt/case_store.q_defaults). The app keeps
> the values (user_settings.json "mqt_case").

**Imports:** [[engine.mqt.case_store]], [[settings]]
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `ask` | 22 | Modal. c = the remembered {"mfo", "xr", "scr_x", "scr_at", "qmax", "qmin"} (any may be missing); cases = the |
<!-- auto:end -->

## In context

The **MQT Build Cases** window (engineer, 2026-11-07): opened by [[gui.app]] `_build_cases` (the checklist's
Build Cases button) when [[engine.mqt.case_store]] finds a ticked test's case missing. Lists them (each at its row's
SCR) and asks X/R, MFO, Qmax / Qmin (follow the MFO; editable). OK writes MFO / X/R back to the form and starts the
`mqt_cases` run ([[engine.mqt.runner]] `build`). Test page: [[mqt]].
