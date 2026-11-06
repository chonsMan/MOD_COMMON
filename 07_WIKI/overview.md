---
type: hub
sources:
  - MOD_PSSE/CLAUDE.md
  - MOD_PSSE/06_MARKDOWN/PSSE_Test_Runner_README.md
updated: 2026-11-06
tags: [hub]
---
# MOD_PSSE overview

**What it is:** tools for NERC **MOD-026 / MOD-027** generator model validation, **PRC-029-1** ride-through tests and
**MQT** (Model Quality Tests for ISO interconnection submissions), all in **PSS®E 36.6**, for inverter-based plants
(IBR: REGC / REEC units under a plant controller: REPCA1, REPCC, PLNTB1 / PLNTBU1, HPLNTDU). The active code is the
**PSS®E Test Runner GUI** in `04_GUI_V1`, a port of the PSLF Test Runner (`MOD_PSLF\04_GUI_V3`).

## How it fits together

- [[two-process-architecture]]: a Tkinter GUI ([[gui.app]]) that never imports psspy, and one headless worker
  ([[run_worker]]) per run, which runs PSS®E in-process ([[engine.psse_session]]).
- [[registry-driven-tests]]: every test is a `TestDef` in [[engine.registry]]; the form, the worker and the plots
  come from it.
- [[run-pipeline]]: one run = case -> load flow -> DYR -> channels -> initialize -> run -> step -> read the `.out`
  ([[engine.run_test]]), into a self-contained [[run-folder]].
- Suites run one worker per step into subfolders: [[prc-029-1]] ([[engine.prc.runner]]) and [[mqt]]
  ([[engine.mqt.runner]]).
- Shared with the PSLF app: [[mod_runner-package]] in `MOD_COMMON\mod_runner` (plots, play-in, Runs panel,
  Calculator, profile editor).

## Test categories

| Category | Page | What for |
|---|---|---|
| MOD | [[mod-tests]] | MOD-026 / 027 validation against measured play-in data |
| BENCH | [[bench-tests]] | The MOD tests without play-in (benchmarking, debugging) |
| PRC | [[prc-029-1]] | PRC-029-1 voltage / frequency ride-through |
| MQT | [[mqt]] | ISO model quality tests (PJM, SRP, MISO built) |
| Tools | [[state-estimation-test]], [[inspect-case]], [[diagram]], [[calculator]] | Set up and inspect cases |

## Key ideas

[[state-estimation]] · [[wmod-control-modes]] · [[pom-branch]] · [[ppc-families]] · [[plbvf1-playback]] ·
[[scr-and-zsorce]] · [[play-in-initialization]] · [[mqt-plans-and-operating-points]] · [[mqt-kept-cases]] ·
[[mqt-profile-workbooks]] · [[lvrt-lag-tap-guard]] · [[trip-detection]] · [[results-and-channels]] ·
[[feed-forward]] · [[workspace-and-folders]] · [[packaging]]

## Where to start

- Using it: [[run-the-gui]], [[run-headless]].
- Changing it: [[add-a-test]], [[check-mqt]], [[wrap-up]]; design rules in [[source-claude-md]].
- History: [[decisions]], [[log]].
