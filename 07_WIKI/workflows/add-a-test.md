---
type: workflow
sources:
  - MOD_PSSE/CLAUDE.md (Registry-driven)
  - MOD_PSSE/04_GUI_V1/engine/registry.py (header)
updated: 2026-11-06
tags: [workflow, dev]
---
# Add a test

1. A `TestDef` in [[engine.registry]] (key, label, category, fields) ([[registry-driven-tests]]).
2. A plot in `mod_runner/plotting/plots.py` ([[mod_runner.plotting.plots]]; shared with PSLF: [[mod_runner-package]]).
3. Either a disturbance in [[engine.disturbances]] (a step via `change_wnmod_var` / `change_cctbusomod_var`,
   [[ppc-families]]) or `playback="vreg"/"freg"` for a PLBVF1 grid step ([[plbvf1-playback]]).
4. Update `MOD_COMMON\PARITY.md` (the PSLF app's row), the README ([[source-readme]]) and this wiki.

An MQT test is data, not code: a row in `plans\<REGION>.json` or just a new workbook in the region's
`MQT_PROFILES` folder ([[mqt-plans-and-operating-points]], [[mqt-profile-workbooks]]).

House rules ([[source-claude-md]]): minimum code, surgical changes, match the style, paths only in [[settings]],
nothing imported from `03_COMMON_SCRIPTS` or `00_DO_NOT_ALTER`.
