---
type: test
sources:
  - MOD_PSSE/04_GUI_V1/engine/registry.py
  - MOD_PSSE/06_MARKDOWN/PSSE_Test_Runner_README.md (Tests)
updated: 2026-11-06
tags: [test, mod]
---
# MOD tests (MOD-026 / MOD-027)

Category **MOD**: model validation against measured play-in data. Each is one run ([[run-pipeline]]) with
[[play-in-initialization]] on by default.

| Key | Test | What happens |
|---|---|---|
| `flat_run` | Flat Run | no disturbance; the case must stay flat |
| `bump_test` | Bump Test (3-phase fault) | `dist_3phase_bus_fault` / `dist_clear_fault`, as the IBR tool's bump test (MOD and BENCH only, not PRC) |
| `mod026_vref` | Vref Step | plant controller VAR 1 stepped ([[ppc-families]], [[engine.disturbances]]) |
| `mod026_vreg` | Vreg Step | the grid voltage stepped by PLBVF1 ([[plbvf1-playback]]); POC-slack lines first set to the form's R / X / B (`tie_lines.sav`, [[engine.network]]) |
| `mod027_fref` | Fref Step | VAR 3 = 1 - f_ref / f_base |
| `mod027_freg` | Freg Step | the grid frequency stepped by PLBVF1 |
| `state_estimation` | State Estimation | the case tool, see [[state-estimation-test]] |

- Vreg / Freg profile: a single step (initial = play-in V0 or the SAV's POC voltage), or an Excel sheet
  ([[mod_runner.playback]]; replaces `plb_template.xlsx`).
- Vref / Fref Step can add [[feed-forward]].
- Plots: [[mod_runner.plotting.plots]] (POC vs measured). The [[calculator]] helps set up the step conditions.
- Without play-in data: [[bench-tests]].
