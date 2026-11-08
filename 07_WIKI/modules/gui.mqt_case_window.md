---
type: module
module: gui.mqt_case_window
area: app
source: MOD_PSSE\04_GUI_V1\gui\mqt_case_window.py
source_sha: f139c063e819
updated: 2026-11-07
tags: [module, app]
---
# gui.mqt_case_window

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\mqt_case_window.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/mqt_case_window.py)  ·  86 lines  ·  v1

> **Purpose:** The MQT Build Cases window (engineer, 2026-11-07; MQT v2 plan section 13): the ticked tests' cases not in
> `01_MODELS\_se_cases` yet (each at its checklist row's SCR) and what they're built with: X/R (5), MFO, Qmax
> (+32.87 % of the MFO) and Qmin (-32.87 % for a BESS, 0 for PV), all editable. OK = the Build Cases run
> (engine/mqt/runner.build).
>
> **Notes:** Qmax / Qmin follow the MFO as it is typed (engine/mqt/case_store.q_defaults). BESS = the form's Plant
> Pmin &lt; 0 (plan.applies).

**Imports:** [[engine.mqt.case_store]]
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `ask` | 18 | Modal. s = case_store.case_inputs (MFO may be None); todo = the missing cases (None = unknown until the MFO is |
<!-- auto:end -->

## In context

The **MQT Build Cases** window (engineer, 2026-11-07): opened by [[gui.app]] `_build_cases` (the checklist's
Build Cases button) when [[engine.mqt.case_store]] finds a ticked test's case missing. Lists them (each at its row's
SCR) and asks X/R, MFO, Qmax / Qmin (follow the MFO; editable). OK writes MFO / X/R back to the form and starts the
`mqt_cases` run ([[engine.mqt.runner]] `build`). Test page: [[mqt]].
