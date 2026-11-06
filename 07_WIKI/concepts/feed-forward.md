---
type: concept
sources:
  - MOD_PSSE/06_MARKDOWN/completed/Feed_Forward_Plan.md
  - MOD_PSSE/04_GUI_V1/engine/playback.py
updated: 2026-11-06
tags: [concept, mod, playback]
---
# Feed forward (Vref / Fref Step)

A Vref or Fref Step that also plays a **measured** POC voltage (Vref) or frequency (Fref) at the grid from the
user's `.plb`, as-is (absolute values, no shift). Form fields `feed_forward` + `playback_file`.

- The run's TestDef gets `playback="ffwd"` ([[engine.run_test]] `_run_dynamic`); [[engine.playback]]
  `prepare_feed_forward` copies the `.plb` into the run folder as `ffwd.plb` and writes the playback DYR
  ([[plbvf1-playback]]); the step goes to the plant controller as usual ([[engine.disturbances]]).
- Learned from how Three Corners did it; built and verified 2026-10-26 ([[source-feed-forward-plan]]).
- PSLF version on hold.
