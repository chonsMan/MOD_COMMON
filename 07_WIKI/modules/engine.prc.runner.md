---
type: module
module: engine.prc.runner
area: app
source: MOD_PSSE\04_GUI_V1\engine\prc\runner.py
source_sha: 27fe49988eb8
updated: 2026-11-06
tags: [module, app]
---
# engine.prc.runner

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\prc\runner.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/prc/runner.py)  ·  202 lines  ·  v1

> **Purpose:** PRC-029-1 suite: lead/lag cases from the base case, then each test step, one subfolder per step
>
> **Notes:** Plan: `06_MARKDOWN\PRC029_Tests_Plan.md` (sections 2-3).
> `<run>\config.json`, meta.json, log.txt, prc_summary.json
> `<run>\00_base` ... 08_lfrt   each a normal run folder with its own config.json / meta.json / log.txt
> Each step runs in its own worker process (run_worker.py `<config>` `<folder>`), as every GUI run does: PSS(R)E
> keeps a loaded DYR open across psseinit, and DELT / channels carry over, so steps can't share a process.
> This process never starts PSS(R)E; 00_base reads the base case.
> Lead/lag: State Estimation on the POM branch from the SAV, P0 = the base case's POM P, V0 (p.u.) at the
> POM from bus (= MPT HV bus) = the base case's unless v_lead / v_lag is given, full lead / lag at the POC pf,
> QT/QB limits (WMOD 1). A failed step skips only the steps that need it; everything else still runs.
> use_existing: HVRT / LVRT run on the given sav_lead / sav_lag as they are (no 00_base, no SE steps).

**Imports:** [[engine.network]], [[engine.prc.suite]], [[engine.psse_session]], [[engine.registry]], [[engine.run_test]], [[settings]]
**Imported by:** [[engine.mqt.runner]], [[engine.run_test]], [[engine.se_cases]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `read_base` | 33 | 00_base step (prc_base): POM branch, P/Q at the POM and V at the POM from bus (MPT HV bus). Read-only. |
| def | `_base_config` | 56 |  |
| def | `_se_config` | 60 |  |
| def | `_t_stop` | 72 |  |
| def | `_profile_rows` | 78 | (file stem, the edited rows or None) of a test's profile (v["profiles"]: from the PRC Profiles window). |
| def | `_test_config` | 84 |  |
| def | `_step` | 95 | Run one step in its own worker process into sub_dir; its output is echoed here. Returns its meta.json. |
| def | `_skip` | 115 |  |
| def | `run` | 121 |  |
<!-- auto:end -->

## In context

The [[prc-029-1]] suite: base, lead / lag SE, then the tests, one worker each.
