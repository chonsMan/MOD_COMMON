---
type: module
module: engine.mqt.match
area: app
source: MOD_PSSE\04_GUI_V1\engine\mqt\match.py
source_sha: 1eb9578668f3
updated: 2026-11-06
tags: [module, app]
---
# engine.mqt.match

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\mqt\match.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/mqt/match.py)  ·  105 lines  ·  v1

> **Purpose:** Does the loaded SAV look like the case a test expects? (MQT v2 plan section 13 items 4, 5, 9, 12)
>
> **Notes:** PSS(R)E-free (the GUI uses it). The case's facts come from the "Find POM buses" read of the SAV
> (run_test._stage_state_estimation: "case" = slack bus / id / MBASE / ZSORCE, POM branch P / Q, POM from bus
> V p.u.). A test's expectation is its plan operating point (plan.resolve_op words: Pmax / Pmin / n %, Q0 /
> Qmax / Qmin, V, SCR). Only a warning, never a block (engineer, 2026-11-06): the engineer may run any test on
> any case, e.g. MISO SVD / HVRT / LVRT on an SCR 1000 case though the plan expects SCR 3.
> SCR of the case = MBASE / (|ZSORCE| x MFO) (the MQT SCR rule, mqt/suite.scr_impedance). The SCR test builds
> its own SCRs, so its SCR isn't compared.
> Qmax / Qmin: Q_SHARE of Pmax (MW) at the POC = MPT HV side (MISO: BPM-015 r32 I-5, 32.87 % = 0.95 pf;
> Qmin 0 unless the plant charges, Pmin &lt; 0; engineer 2026-11-06). A region not in Q_SHARE: only the sign.

**Imports:** [[engine.mqt.plan]]
**Imported by:** [[engine.mqt.runner]], [[gui.mqt_checklist]], [[gui.mqt_panel]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `case_scr` | 25 | (SCR, X/R) of the case's slack ZSORCE; SCR None without an MFO or a ZSORCE. |
| def | `describe` | 36 | 'SCR 1000 (X/R 5) · POM 400.0 MW / +0.0 MVAr / 1.000 p.u.' for the form. |
| def | `expected_q` | 52 | MVAr the operating point's Q stands for, or None when only its sign is known. |
| def | `differences` | 70 | Short notes where the case isn't what the test expects ([] = matches, or nothing to compare). |
| def | `short` | 103 | '≠ SCR, Q' for the checklist row. |
<!-- auto:end -->

## In context

MQT v2 plan §13 items 4, 5, 9, 12 (engineer, 2026-11-06): the cases are made by hand ([[state-estimation-test]]),
so an MQT run takes the loaded SAV as it is and only *says* when a test's expected case (its operating point,
[[mqt-plans-and-operating-points]]) differs. Used by [[gui.mqt_checklist]] (row marks, the case line, **Matching**),
[[engine.mqt.runner]] (`00_case`, each step's `case_notes`) and [[gui.mqt_panel]].

- The case facts come from [[engine.run_test]] `_case_facts` (the "Find POM buses" read): slack MBASE / ZSORCE, POM
  P / Q / V as saved.
- SCR = MBASE / (|ZSORCE| × MFO), the inverse of [[engine.mqt.suite]] `scr_impedance` ([[scr-and-zsorce]]).
- Tolerances: SCR 5 %, P / Q 1 % of Pmax (≥ 1 MW / MVAr), V 0.005 p.u. MISO Qmax / Qmin from `Q_SHARE` (32.87 % of
  Pmax at the POC, [[miso-bpm-015]]); other regions only the sign.

Gotcha: a SAV saved straight from a load flow keeps its own POM Q (Robin_SCR1000.sav: −68.9 MVAr), so even an SCR 1000
Pmax / Q0 test gets a Q mark until the case is state-estimated to Q0.
