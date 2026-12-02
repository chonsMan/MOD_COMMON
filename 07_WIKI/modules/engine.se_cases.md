---
type: module
module: engine.se_cases
area: app
source: MOD_PSSE\04_GUI_V1\engine\se_cases.py
source_sha: 4b1b3fc09ea0
updated: 2026-12-02
tags: [module, app]
---
# engine.se_cases

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\se_cases.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/se_cases.py)  ·  136 lines  ·  v1

> **Purpose:** State Estimation test extras (MQT v2 plan section 13, engineer 2026-11-06): the slack's ZSORCE for a list of
> SCRs (one SAV each), a 10 s flat run on every saved case, and a summary next to each SAV
>
> **Notes:** `06_MARKDOWN\MQT_V2_Plan.md` section 13 items 1-3, 10, 11. Run from run_test._run_state_estimation.
> SCR: ZSORCE is dynamics only, so one state estimation serves every SCR (section 12 item 2); each SCR is set
> on the solved case with the MQT rule (mqt/suite.set_scr: short circuit MVA = SCR x MFO at X/R) and saved as
> `<SAV` `out>_SCR<n>.sav`. The SCR reached is read back from the saved ZSORCE (MBASE / (|Z| x MFO)).
> SCR on a line (settings.SCR_AT_LINE, engineer 2026-11-11): the line's R / X moves the load flow, so each SCR
> is set on the input SAV before its own SE (run_test._run_state_estimation) and read back from the line.
> Flat run: the MOD Flat Run test (registry "flat_run", the DYR as it is) on each saved case, in its own
> worker process (PSS(R)E keeps a DYR across psseinit), into `<run>\flat_<case>`. Pass = POC P, Q and V move
> no more than FLAT_TOL from t = 0. A failed flat run is a warning; the case is still saved.
> Summary: `<case>.json` beside `<case>.sav` (inputs, SE result, SCR reached, POC at t = 0, flat run).

**Imports:** [[engine.mqt.suite]], [[engine.prc.runner]], [[engine.psse_session]], [[settings]]
**Imported by:** [[engine.mqt.case_store]], [[engine.run_test]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `parse_scrs` | 31 | The form's SCR list ("1000, 3") -> [1000.0, 3.0]; blank -> []. |
| def | `case_path` | 49 | `<SAV` `out>_SCR<n>.sav` |
| def | `read_scr` | 55 | The slack's ZSORCE in the case in memory, and the SCR / X/R it gives (SCR needs the MFO); at |
| def | `check_scr` | 71 | Raise unless the case read back (read_scr) has this SCR. |
| def | `save_scr_cases` | 77 | Set each SCR on the solved case in memory and save it. Returns [{"scr", "sav", zsorce, scr/xr reached}]. |
| def | `flat_run` | 93 | The MOD Flat Run on sav in its own worker into sub_dir. Returns {"status", "pass", "drift", "t0", ...}. |
| def | `write_summary` | 125 | `<case>.json` beside the case's SAV. Returns its path. |
<!-- auto:end -->

## In context

The State Estimation test's extras from MQT v2 plan §13 (engineer, 2026-11-06), called by [[engine.run_test]]
`_run_state_estimation` after the SE ([[engine.state_estimation]]) and the [[lvrt-lag-tap-guard]]:

- `save_scr_cases`: the SE runs once (ZSORCE is dynamics only, [[scr-and-zsorce]]); each SCR of the form's list is set
  with [[engine.mqt.suite]] `set_scr` and saved as `<SAV out>_SCR<n>.sav`; the SCR is read back from the saved ZSORCE.
- `flat_run`: the MOD Flat Run on each saved case in its own worker ([[engine.prc.runner]] `_step`), pass when the POC
  P / Q / V move ≤ 1 MW / 1 MVAr / 0.001 p.u.
- `write_summary`: `<case>.json` beside the SAV.

Gotcha: the case is reloaded from the SE's saved SAV before the SCRs are set, because the lag tap guard leaves its
latched prediction in memory. PRC's lead / lag steps pass `flat_run=False`. Test page: [[state-estimation-test]].
