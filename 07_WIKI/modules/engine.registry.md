---
type: module
module: engine.registry
area: app
source: MOD_PSSE\04_GUI_V1\engine\registry.py
source_sha: eff8275cae09
updated: 2026-11-08
tags: [module, app]
---
# engine.registry

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\registry.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/registry.py)  ·  433 lines  ·  v1 (from the PSLF GUI, 04_GUI_V3)

> **Purpose:** Test definitions. The GUI form, the worker, and the plots are all driven from this table.
>
> **Notes:** PSS(R)E-free. To add a test: add a TestDef here (+ a plot in mod_runner/plotting/plots.py, + a disturbance in
> engine/disturbances.py if it applies a step, or playback="vreg"/"freg" for a PLBVF1 grid step).

**Imports:** [[engine.mqt.plan]], [[engine.prc.suite]], [[settings]]
**Imported by:** [[engine.mqt.runner]], [[engine.prc.runner]], [[engine.run_test]], [[gui.app]], [[gui.test_form]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `Field` | 19 |  |
| class | `TestDef` | 40 |  |
| def | `_sav` | 61 |  |
| def | `_dyr` | 65 |  |
| def | `_csv` | 69 |  |
| def | `_play_in_fields` | 77 |  |
| def | `_t_stop` | 88 |  |
| def | `_t_step` | 92 |  |
| def | `_playback_fields` | 103 |  |
| def | `_feed_forward_fields` | 126 |  |
| def | `_add` | 160 |  |
| def | `_debug_fields` | 275 |  |
| def | `_prc_t_stop` | 295 |  |
| def | `_form_plant_regions` | 351 |  |
| def | `tests_in` | 410 |  |
| def | `get` | 420 |  |
<!-- auto:end -->

## In context

The table every form, worker and plot comes from ([[registry-driven-tests]]).
