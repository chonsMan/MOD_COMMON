---
type: module
module: engine.network
area: app
source: MOD_PSSE\04_GUI_V1\engine\network.py
source_sha: 0588e2fe0c91
updated: 2026-11-06
tags: [module, app]
---
# engine.network

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\network.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/network.py)  ·  181 lines  ·  v1

> **Purpose:** Vreg Step: set every line between the POC and the slack to the form's R/X/B and save the case.
> State Estimation: find the POM branch, the MPT(s) and the units' regulated bus from the case (find_pom, no
> DYR needed). The Buses tab's table (bus_table).
>
> **Notes:** abrn* with FLAG = 1 returns in-service non-transformer branches only, so transformers are never touched.
> branch_chng_3 REALAR(1..3) = R, X, B (p.u. on the system base). The route itself comes from
> mod_runner.network.tie_lines (shortest route(s), parallel circuits included).

**Imports:** [[engine.psse_session]], [[mod_runner.network]]
**Imported by:** [[engine.lag_tap_guard]], [[engine.mqt.cases]], [[engine.prc.runner]], [[engine.run_test]], [[engine.state_estimation]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `stiffen_case` | 19 | Load sav, set the POC-slack lines to r/x/b, solve and save `<run>\tie_lines.sav`. Returns (sav, record). |
| def | `_same_kv` | 54 |  |
| def | `find_pom` | 58 | POM branch of the loaded case, from the topology alone (read-only). |
| def | `bus_table` | 166 | Every bus in the case for the GUI's Buses tab: [{"bus", "name", "kv", "type", "area", "zone", "v", "angle", |
<!-- auto:end -->

## In context

Vreg tie-line stiffening, `find_pom` ([[pom-branch]]) and the Buses tab table.
