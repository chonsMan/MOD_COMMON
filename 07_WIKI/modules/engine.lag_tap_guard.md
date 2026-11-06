---
type: module
module: engine.lag_tap_guard
area: app
source: MOD_PSSE\04_GUI_V1\engine\lag_tap_guard.py
source_sha: 58903d5fe431
updated: 2026-11-06
tags: [module, app]
---
# engine.lag_tap_guard

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\lag_tap_guard.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/lag_tap_guard.py)  ·  183 lines  ·  v1

> **Purpose:** LVRT lag tap guard. After a full-lag state estimation, predict each inverter's post-fault terminal voltage
> with a load flow; if it is over REEC Vup - VUP_MARGIN, find the smallest MPT tap (real steps) that brings it
> under and re-run the SE with that tap as a limit. Keeps the plant from latching at P = 0 after the LVRT dip
> (and tripping on its overvoltage relay) without touching the dynamic model.
>
> **Notes:** Training guide L01 (`MOD_COMMON\06_MARKDOWN\Training\IBR` `Models\L01_LVRT_Trip_REEC_Vup_Latch.md`). After a deep dip in the lag case
> the REEC Iq lag takes Qext / Vt_filt with Vt_filt still near the dip voltage, so Iq clamps at Imax and
> Ip = 0; while Vt > Vup (Voltage_dip = 1) it stays frozen. That state is a load flow: every adjusted unit at
> P = 0 and Q = Imax x V x MBASE (WMOD 1, QT = QB = Q, taps locked). It matched every Scatter Wash lag run to
> 0.001 p.u. Imax is the most Iq the latch can hold (VDL1, Kqv or P priority only lower it), so the
> prediction errs high (safe side).
> Vdip / Vup / Imax come from the DYR (dyre_new into this session). Every prediction is in memory on a
> reloaded copy of the SE's saved case; nothing here is saved. The SE itself only sees lag_tap_limit
> (state_estimation.py, marked "LVRT lag tap guard").

**Imports:** [[engine.network]], [[engine.plant_tools]], [[engine.psse_session]], [[engine.state_estimation]]
**Imported by:** [[engine.run_test]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_read_reec` | 33 | {(bus, id): {"model", "vdip", "vup", "imax", "pqflag", "mbase"}} of the units with a REEC model in the DYR. |
| def | `_predict` | 53 | {(bus, id): post-fault terminal V} with every checked unit latched (P = 0, Q = Imax x V x MBASE), or None if |
| def | `_check` | 73 | (pre-fault V, post-fault V or None) per unit for the SE's case with the MPT taps set to taps (None = as saved). |
| def | `_passes` | 84 |  |
| def | `_search` | 88 | Smallest tap move (whole steps, every MPT together, in the direction that lowers the plant side) whose |
| def | `run` | 109 | result: the full-lag SE's return value; rerun(lag_tap_limit) re-runs the SE (same inputs) and returns its |
<!-- auto:end -->

## In context

[[lvrt-lag-tap-guard]] for the PRC lag case.
