---
type: concept
sources:
  - MOD_PSSE/04_GUI_V1/engine/state_estimation.py (header)
  - MOD_PSSE/06_MARKDOWN/completed/State_Estimation_Control_Modes.md
  - MOD_PSSE/CLAUDE.md (Verified facts)
updated: 2026-11-06
tags: [concept, state-estimation]
---
# State estimation

Adjust a case until the flow on the [[pom-branch]] (or at the slack, `at_slack`) matches target **P0 / Q0 / V0**,
then save a new SAV. Code: [[engine.state_estimation]] `run_state_estimation`; backbone: the standalone
[[scripts.stateEstimation_v36]].

## The loop

Every online, non-slack machine goes to **WMOD 3** (fixed Q from WPF, [[wmod-control-modes]]) starting from
P = Q = 0. Each iteration: solve (`fdns`), spread the P / Q error over the machines by MBASE share, set each
machine's WPF for its new Q, move the slack scheduled voltage by the V error.

## Deliberate differences from the script (found on Golden Triangle I)

- Stops at tolerance (`settings.SE_P_TOL` 0.1 MW, `SE_Q_TOL` 0.1 MVAr, `SE_V_TOL` 0.0001 p.u., at most
  `SE_N_ITER` 20); the script always ran 10 iterations.
- Units at P = 0 in the base case (dispatched off) are left alone.
- P stays within PMIN..PMAX opened by `LIMIT_MARGIN` (5 %, engineer 2026-10-19); the error goes only to units that
  can still move that way; fails when P0 is outside the units' total limits.
- Q error only to units with P (a unit at P = 0 makes no Q in WPF mode).

## Options

- **ctrl_mode** 0 / 1 / 2: solve in WMOD 3, then switch every adjusted unit to that mode bumplessly (QT / QB
  restored and opened by `LIMIT_MARGIN`; plant VS = the solved voltage at the regulated bus).
- **q_target** `lag` / `lead` (full lag = +Q out, full lead = -Q in) with `q_basis`:
  `poc` (Q0 = ±|P0|·tan(acos pf)) or `inverter` (every unit held at its SAV QT / QB, ramped over `Q_RAMP` = 10
  iterations; Q is the result). MPT taps move each iteration the LV bus is outside `LV_BAND` 0.99-1.01 p.u.
  (rounded to real tap steps); capacitors in for lag, out for lead.
- **reg_bus**: match V0 there instead of the POM from-bus.
- **lag_tap_limit**: the only hook of the [[lvrt-lag-tap-guard]].

## Used by

[[state-estimation-test]] (the tool), [[play-in-initialization]] (MOD tests; cached in `_se_cache`),
[[prc-029-1]] lead / lag cases (WMOD 1, POC pf), [[mqt-plans-and-operating-points]] cases (WMOD 3, inverter Qmax /
Qmin; [[mqt-kept-cases]]).

Gotcha: in WMOD 3 PSS®E sets QT = QB = Q, so a SAV saved after an SE has no Q limits left; the SE reads QT / QB
first and restores them (Cranberry Point, 2026-10-14). An MQT Qmax / Qmin point on such a SAV stops with the
reason.
