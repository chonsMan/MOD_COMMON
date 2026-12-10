---
type: module
module: engine.mqt.match
area: app
source: MOD_PSSE\04_GUI_V1\engine\mqt\match.py
source_sha: 74cdd087a645
updated: 2026-12-02
tags: [module, app]
---
# engine.mqt.match

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\mqt\match.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/mqt/match.py)  ·  45 lines  ·  v1

> **Purpose:** The loaded SAV's SCR and description (the MQT form's case line and the run's 00_case; MQT v2 plan section
> 13). No warnings and no fit check (engineer, 2026-11-07: the SCR group buttons tick the whole group)
>
> **Notes:** PSS(R)E-free (the GUI uses it). The case's facts come from the "Find POM buses" read of the SAV
> (run_test._stage_state_estimation: "case" = slack bus / id / MBASE / ZSORCE, POM branch P / Q, POM from bus
> V p.u.). Any test runs on any case.
> SCR of the case = MBASE / (|ZSORCE| x MFO) (the MQT SCR rule, mqt/suite.scr_impedance).

**Imports:** nothing in the wiki
**Imported by:** [[engine.mqt.runner]], [[gui.mqt_checklist]], [[gui.mqt_panel]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `case_scr` | 15 | (SCR, X/R) of the case's slack ZSORCE, or of the line at the slack when the SCR is on it ("line": [from, to, |
| def | `describe` | 30 | 'SCR 1000 (X/R 5) · POM 400.0 MW / +0.0 MVAr / 1.000 p.u.' for the form. |
<!-- auto:end -->

## In context

MQT v2 plan §13 (engineer, 2026-11-06 / -07): the cases are made by hand ([[state-estimation-test]]) and an MQT run
takes the loaded SAV as it is. This module only describes the SAV (`describe`: SCR from the ZSORCE that
[[engine.run_test]] `_case_facts` reads, and the MFO; POM P / Q / V) for [[gui.mqt_checklist]], [[engine.mqt.runner]]
(`00_case`) and [[gui.mqt_panel]]. No warnings and no fit check (2026-11-07: the SCR group buttons tick the whole group;
the P / Q fit check unticked everything on a case that fit none, so `differences` / `expected_q` were removed).
SCR = MBASE / (|ZSORCE| × MFO), the inverse of [[engine.mqt.suite]] `scr_impedance` ([[scr-and-zsorce]]).
