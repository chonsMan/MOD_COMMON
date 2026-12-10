---
type: module
module: engine.registry
area: app
source: MOD_PSSE\04_GUI_V1\engine\registry.py
source_sha: 748ebf4dea50
updated: 2026-12-04
tags: [module, app]
---
# engine.registry

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\registry.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/registry.py)  ·  448 lines  ·  v1 (from the PSLF GUI, 04_GUI_V3)

> **Purpose:** Test definitions. The GUI form, the worker, and the plots are all driven from this table.
>
> **Notes:** PSS(R)E-free. To add a test: add a TestDef here (+ a plot in mod_runner/plotting/plots.py, + a disturbance in
> engine/disturbances.py if it applies a step, or playback="vreg"/"freg" for a PLBVF1 grid step).

**Imports:** [[engine.mqt.plan]], [[engine.prc.suite]], [[settings]]
**Imported by:** [[engine.mqt.runner]], [[engine.prc.runner]], [[engine.run_test]], [[gui.app]], [[gui.test_form]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `Field` | 19 |  |
| class | `TestDef` | 42 |  |
| def | `_sav` | 63 |  |
| def | `_dyr` | 67 |  |
| def | `_csv` | 71 |  |
| def | `_play_in_fields` | 79 |  |
| def | `_t_stop` | 90 |  |
| def | `_t_step` | 94 |  |
| def | `_playback_fields` | 105 |  |
| def | `_feed_forward_fields` | 128 |  |
| def | `_add` | 162 |  |
| def | `_debug_fields` | 279 |  |
| def | `_prc_t_stop` | 299 |  |
| def | `_form_plant_regions` | 355 |  |
| def | `tests_in` | 425 |  |
| def | `get` | 435 |  |
<!-- auto:end -->

## In context

The table every form, worker and plot comes from ([[registry-driven-tests]]).
