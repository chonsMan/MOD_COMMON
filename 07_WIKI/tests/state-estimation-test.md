---
type: test
sources:
  - MOD_PSSE/04_GUI_V1/engine/run_test.py
  - MOD_PSSE/06_MARKDOWN/completed/State_Estimation_Control_Modes.md
updated: 2026-11-06
tags: [test, tool, state-estimation]
---
# State Estimation (the tool)

Test key `state_estimation` (MOD) / `debug_state_estimation` (BENCH): make a new SAV at target P0 / Q0 / V0 on the
POM branch ([[state-estimation]]), without a dynamic run ([[engine.run_test]] `_run_state_estimation`).

- Form: SAV in / out, targets (or **Targets from play-in**, [[gui.test_form]]), Q target (`Q0`, `Full lag`,
  `Full lead`: `settings.SE_Q_TARGETS`), control mode (`settings.SE_CTRL_MODES`, default WMOD 1:
  [[wmod-control-modes]]), measure at the slack generator (`at_slack`), regulated bus = V0 bus.
- "Find POM buses" (`se_stage`, [[engine.network]] `find_pom`) fills the POM fields and the Buses tab
  ([[gui.bus_panel]]).
- Built and verified on Cranberry Point 2026-10-14/15 ([[source-state-estimation-control-modes]]).
