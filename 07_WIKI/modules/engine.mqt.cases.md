---
type: module
module: engine.mqt.cases
area: app
source: MOD_PSSE\04_GUI_V1\engine\mqt\cases.py
source_sha: 8fbd2d3b8180
updated: 2026-11-06
tags: [module, app]
---
# engine.mqt.cases

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\mqt\cases.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/mqt/cases.py)  ·  245 lines  ·  v2

> **Purpose:** An MQT operating point's case (an mqt_case step): the state estimation of the base SAV to the point's P / Q /
> V at the POM, then the slack's ZSORCE for the point's SCR; saved as `<step>\case.sav` for its tests, and kept
> in `_runs\_mqt_cases\<base` SAV `name>\<point>.sav` for later runs.
>
> **Notes:** Plan: `06_MARKDOWN\MQT_V2_Plan.md` sections 3, 7 and 12.
> Made once per base SAV (engineer, 2026-11-05): a run uses the kept case when it was built from the same base
> SAV (path, size, mtime), targets, POM branch, SE settings and SCR source; the DYR is never part of it, so a
> DYR change reuses every case. v["rebuild_after"] (epoch; the form's Rebuild cases) makes a case kept before
> then again. A case kept under another name with the same base and targets gives its state estimation (the
> SCR doesn't change the power flow: ZSORCE is dynamics only; SCR 3 and SCR 20 solved the same on Robin), so
> one SE per P / Q / V; only ZSORCE differs.
> SCR: blank = the base SAV's own ZSORCE; else the MQT SCR rule (suite.set_scr: ZSORCE = MBASE / (MFO x SCR)
> at X/R).
> State estimation: engine/state_estimation.py on the POM branch (the form's override, else find_pom), V0 in
> p.u. at the POM from bus; Q0 as given, or full lag / lead with every unit at its SAV QT / QB (Qmax / Qmin are
> the inverter limits, MQT v2 decision 12); a Qmax / Qmin point stops when a unit has QT = QB (a SAV saved in
> WMOD 3 has no limits left). The units end in WMOD 3 (fixed Q from WPF), as MOD's play-in initialization and
> as Robin's own cases. Only converged cases are kept; one that doesn't converge fails the step (its tests are
> then skipped).

**Imports:** [[engine.mqt.suite]], [[engine.network]], [[engine.plant_tools]], [[engine.psse_session]], [[engine.state_estimation]], [[settings]]
**Imported by:** [[engine.mqt.runner]], [[engine.run_test]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_file_id` | 43 |  |
| def | `_se_key` | 48 | What the state estimation depends on (not the SCR, not the DYR). |
| def | `_scr_source` | 56 | Where the case's grid strength comes from (part of what a kept case must match). |
| def | `store_dir` | 63 | `_runs\_mqt_cases\<base` SAV name>: the kept cases of one base SAV. |
| def | `_file_name` | 68 |  |
| def | `_read` | 72 |  |
| def | `_usable` | 80 |  |
| def | `_zsorce` | 84 |  |
| def | `_set_zsorce` | 91 |  |
| def | `_check_q_limits` | 98 | Qmax / Qmin hold every unit at its SAV QT / QB, so a unit with QT = QB (saved in WMOD 3) has no limit to go to. |
| def | `_record` | 113 |  |
| def | `_override` | 119 |  |
| def | `use_kept` | 125 | Without PSS(R)E: when the point's kept case matches (as build() would find it), copy it into run_dir as the |
| def | `build` | 154 | v: sav (base), op_name, scr (None = as the base case is), scr_mfo, scr_xr, P0, q_target (None / "lag" / "lead"), |
<!-- auto:end -->

## In context

[[mqt-kept-cases]]: builds or reuses an operating point's case; [[state-estimation]] + [[scr-and-zsorce]].
