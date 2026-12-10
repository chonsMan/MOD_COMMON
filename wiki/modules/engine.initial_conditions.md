---
type: module
module: engine.initial_conditions
area: app
source: MOD_PSSE\04_GUI_V1\engine\initial_conditions.py
source_sha: e9efd52e4bd8
updated: 2026-11-06
tags: [module, app]
---
# engine.initial_conditions

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\initial_conditions.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/initial_conditions.py)  ·  107 lines  ·  v1 (from the PSLF GUI, 04_GUI_V3)

> **Purpose:** "Initialize from play-in": state-estimate the base SAV to the play-in's V0/P0/Q0 and hand back the solved
> case for the test
>
> **Notes:** Replaces the manual workflow (average the play-in, run the state estimation, pick the new SAV).
> The solved case is written to `<run>\initialized.sav`; 01_MODELS is never touched.
> Solved cases are cached in `_runs\_se_cache`, keyed on base SAV (path, size, mtime) + targets + branch +
> tolerances, so re-running the same play-in (e.g. after a DYR tweak) skips the SE iterations.

**Imports:** [[engine.plant_tools]], [[engine.psse_session]], [[engine.state_estimation]], [[mod_runner.play_in]], [[settings]]
**Imported by:** [[engine.run_test]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_cache_key` | 24 |  |
| def | `check_targets` | 34 | Checks that need the case. Returns warnings; raises on anything that would make the SE meaningless. |
| def | `initialize_case` | 49 | State-estimate base_sav to the play-in targets on the PPC's POM branch. Returns (case_sav, record). |
<!-- auto:end -->

## In context

[[play-in-initialization]]: SE to the play-in's first seconds, cached in `_se_cache`.
