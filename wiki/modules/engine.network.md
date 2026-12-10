---
type: module
module: engine.network
area: app
source: MOD_PSSE\04_GUI_V1\engine\network.py
source_sha: f4128342ab5f
updated: 2026-12-02
tags: [module, app]
---
# engine.network

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\network.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/network.py)  ·  170 lines  ·  v1

> **Purpose:** Vreg Step: set the lines between the POC and the slack so the route totals the form's R/X/B; save the case.
> State Estimation: find the POM branch, the MPT(s) and the units' regulated bus from the case (find_pom, no
> DYR needed).
>
> **Notes:** abrn* with FLAG = 1 returns in-service non-transformer branches only, so transformers are never touched.
> branch_chng_3 REALAR(1..3) = R, X, B (p.u. on the system base). The route itself comes from
> mod_runner.network.tie_line_shares (shortest route(s), parallel circuits included, each line's share).

**Imports:** [[engine.psse_session]], [[mod_runner.network]]
**Imported by:** [[engine.lag_tap_guard]], [[engine.prc.runner]], [[engine.run_test]], [[engine.state_estimation]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `stiffen_case` | 19 | Load sav, set the POC-slack lines so the route totals r/x/b, solve and save `<run>\tie_lines.sav`. |
| def | `_same_kv` | 61 |  |
| def | `find_pom` | 65 | POM branch of the loaded case, from the topology alone (read-only). |
<!-- auto:end -->

## In context

Vreg tie-line stiffening, `find_pom` ([[pom-branch]]) and the Buses tab table.
