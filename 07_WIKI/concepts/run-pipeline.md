---
type: concept
sources:
  - MOD_PSSE/04_GUI_V1/engine/run_test.py
  - MOD_PSSE/CLAUDE.md (Pipeline)
updated: 2026-11-06
tags: [concept, pipeline]
---
# Run pipeline

One dynamic run, in [[engine.run_test]] (`_load`, `_run_dynamic`, `execute`):

1. `case` the SAV -> `fnsl` (load flow).
2. Optional grid playback: write the `.plb` and a run-local `<dyr>_playback.dyr` ([[plbvf1-playback]],
   [[engine.playback]]); Vreg first stiffens the POC-slack lines ([[engine.network]] `stiffen_case`).
3. `cong` / `ordr` / `fact` / `tysl` -> `dyre_new` (the DYR).
4. Detect the plant controller(s) ([[ppc-families]], [[engine.plant_tools]] `detect_ppc`) and the
   [[pom-branch]].
5. Add channels with identifiers (`poc_v`, `<unit>_p` ...) so results never depend on channel order
   ([[results-and-channels]]).
6. `strt_2` (initialize; the t = 0 check against targets when initialized from play-in:
   [[play-in-initialization]]).
7. Run to `t_step` -> apply the step ([[engine.disturbances]]: Vref / Fref / Pref VARs, faults) -> run to
   `t_stop`. MQT steps also take the fault path, the Pref path (Plant_ref at each profile time) and the SCR path
   (ZSORCE at each profile time, [[scr-and-zsorce]]).
8. Read the `.out` -> `results.csv`, `channels.csv/json`, `meta.json`, `plot.png` / `units.png`
   ([[run-folder]]).

`01_MODELS` is never written to. Every dynamic test stops when the DYR has a PLBVF1 whose `.plb` isn't in the run
folder (`playback.missing_plb`).
