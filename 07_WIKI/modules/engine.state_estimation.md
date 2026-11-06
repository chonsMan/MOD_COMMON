---
type: module
module: engine.state_estimation
area: app
source: MOD_PSSE\04_GUI_V1\engine\state_estimation.py
source_sha: d525ba8e7b89
updated: 2026-11-06
tags: [module, app]
---
# engine.state_estimation

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\state_estimation.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/state_estimation.py)  ·  467 lines  ·  v1 (from 03_COMMON_SCRIPTS\stateEstimation_v36.py)

> **Purpose:** Adjust the slack voltage and online generator P / power factor until the POM flow (or the slack
> generator, at_slack) matches P0/Q0/V0, then save a new SAV
>
> **Notes:** Same algorithm as the standalone script: every online, non-slack machine is put in WMOD 3 (fixed Q from
> WPF) and started from P = Q = 0; each iteration solves (fdns), spreads the P/Q error over the machines by
> MBASE share, sets each machine's WPF for its new Q, and moves the slack scheduled voltage by the V error.
> Changed here (all found on the Golden Triangle I hybrid case, where the script's case would not
> initialize):
> - stop when P, Q and V are within tolerance (the script always ran 10 iterations)
> - units at P = 0 in the base case (dispatched off, e.g. the PV in a BESS-only test) are left alone
> - each unit's P stays within PMIN..PMAX (opened by LIMIT_MARGIN, 5 %), and the P error goes only to
> units that can still move that way (the script pushed the PV unit to negative P, which REGCA1
> can't initialize)
> - the Q error goes only to units with P, and WPF uses the new P (a unit at P = 0 makes no Q in WPF
> mode, and PSS(R)E rejects its WPF of -0.0)
> ctrl_mode (WMOD) 3 is the above. For 0, 1 and 2 the same loop solves in WMOD 3, then every adjusted unit is
> switched to ctrl_mode (0/1 with the case's QT/QB restored, opened by LIMIT_MARGIN: PSS(R)E sets QT = QB = Q
> in WMOD 3), with its plant VS set to the solved voltage at the SAV's regulated bus (never changed), so the
> solution doesn't move.
> In WMOD 2 the units keep the SE's WPF, so they sit on their (equal, opposite) Q limits.
> at_slack: P/Q = minus the slack bus generation (what the slack absorbs = the plant's export), V = slack
> bus voltage.
> reg_bus: V0 is matched at this bus instead (P/Q still at the POM branch; ignored at_slack, where V0 is
> always at the slack bus). It only picks the voltage
> bus: the case's regulated buses (IREG) are never changed; a unit regulating another bus is a warning.
> q_target "lag" / "lead" (full lag = +Q, vars out; full lead = -Q, vars in) replaces Q0:
> q_basis "poc":      Q0 = +/-|P0| x tan(acos pf) at the measuring point, then the same loop
> q_basis "inverter": every adjusted unit is held at its SAV QT (lag) / QB (lead) through its WPF; only P
> and V are targets, and the measured Q is the result (q_achieved); the units'
> Q ramps to the limit over Q_RAMP iterations (one jump collapses e.g. Golden Triangle)
> each MPT (transformer onto the slack's kV, from find_pom) has its tap moved every iteration its LV bus is
> outside LV_BAND, aimed at 1.0 p.u. and rounded to the tap steps (RMIN + n x STEP; PSS(R)E also rounds a
> winding with tap control, logging an error line for an off-step value). A tap that runs out (or can't get
> closer) is a warning, not a failure.
> capacitors (fixed shunts with Q > 0, switched shunts with capacitive steps; reactors left alone) are put
> in service for full lag and out of service for full lead (as the client lead / lag cases do).
> lag_tap_limit: the only hook of the LVRT lag tap guard (engine/lag_tap_guard.py, run from run_test.py),
> marked "LVRT lag tap guard" below: the tap move never backs off past the guard's tap.
> Plan: `06_MARKDOWN\completed\State_Estimation_Control_Modes.md`

**Imports:** [[engine.network]], [[engine.plant_tools]], [[engine.psse_session]]
**Imported by:** [[engine.initial_conditions]], [[engine.lag_tap_guard]], [[engine.mqt.cases]], [[engine.run_test]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_widen` | 61 | (lo, hi) limits opened by LIMIT_MARGIN of each one's size (a limit at 0, e.g. a PV unit's PMIN, stays 0). |
| def | `_tap_winding` | 66 | (bus, winding number) of the MPT winding whose tap is moved: the HV winding of a 3W, winding 1 of a 2W. |
| def | `_tap` | 72 | RATIO / RMAX / RMIN / STEP / NOMV of the tapped winding (ratios in p.u. whatever the case's CW). |
| def | `_tap_int` | 80 | NTPOSN / CNTRL (auto adjust on) / CNTRL2 (control mode) of the tapped winding. |
| def | `tap_issues` | 88 | Why the tapped MPT winding can't auto adjust, as text for the pre-run warning (GUI): tap positions but no ratio |
| def | `_set_tap` | 110 | Set the tapped winding to ratio t (p.u.), in the case's CW units. Returns the ratio PSS(R)E kept. |
| def | `_move_taps` | 125 | One tap move per MPT whose LV bus is outside LV_BAND, aimed at 1.0 p.u. on the nearest step. Returns True if any |
| def | `_shunts` | 152 | [(kind, bus, id, capacitive MVAr, status), ...] of every fixed and switched shunt with capacitive MVAr > 0 |
| def | `_set_capacitors` | 170 | Put every capacitor (fixed shunt with Q > 0, switched shunt with capacitive steps) in service (on) or out of |
| def | `_switch_mode` | 187 | Put the adjusted units in WMOD `mode`, each plant regulating its SAV regulated bus (unchanged) at the voltage it |
| def | `_at_q_limit` | 208 |  |
| def | `run_state_estimation` | 217 | Returns {"converged", "iterations", "errors": [(p, q, v), ...], "sav_out", "V0_kv", "v_base", "p_range", |
<!-- auto:end -->

## In context

[[state-estimation]] with the [[wmod-control-modes]] options.
