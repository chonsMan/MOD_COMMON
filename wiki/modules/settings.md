---
type: module
module: settings
area: app
source: MOD_PSSE\04_GUI_V1\settings.py
source_sha: c80837b6e775
updated: 2026-12-04
tags: [module, app]
---
# settings

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\settings.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/settings.py)  ·  212 lines  ·  v1

> **Purpose:** Single source of truth for paths and defaults used by the GUI and the engine
>
> **Notes:** Edit paths here only. Nothing in 04_GUI_V1 should hard-code a path anywhere else.
> PSS(R)E is found from the PSSBIN folder of an install; its Python folder is the `PSSPY<major><minor>` next to
> it that matches the running interpreter (36.6 ships PSSPY313 / PSSPY314; this project runs Python 3.14).
> Packaged build (08_BUILD): the exes sit in `<root>\04_GUI_V1\PSSE` Test `Runner\`, so the project layout is
> derived from the exe; per-user config lives in `%APPDATA%\PSSE` Test Runner. build_options.json (written by
> the build) says whether the MOD category and the Calculator are in it; from source they always are.

**Imports:** nothing in the wiki
**Imported by:** [[engine.initial_conditions]], [[engine.mqt.case_store]], [[engine.mqt.plan]], [[engine.mqt.plots]], [[engine.mqt.runner]], [[engine.mqt.suite]], [[engine.playback]], [[engine.prc.plots]], [[engine.prc.runner]], [[engine.prc.suite]], [[engine.psse_session]], [[engine.registry]], [[engine.run_test]], [[engine.se_cases]], [[gui.app]], [[gui.mqt_case_window]], [[gui.settings_dialog]], [[gui.test_form]], [[mod_runner.gui.calculator]], [[mod_runner.gui.compare_bar]], [[mod_runner.gui.report_panel]], [[mod_runner.gui.runs_panel]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_with_mod` | 32 | build_options.json "with_mod" (08_BUILDuild.bat asks); no file (running from source) = True. |
| def | `_read_config` | 44 |  |
| def | `save_config` | 55 | Store workspace / psse_bin / save_dir; the worker process reads the same file when it starts. |
| def | `_sub` | 81 | `path\folder`, or the legacy name when only that exists (an older workspace). |
| def | `set_workspace` | 87 | Workspace = folder holding MODELS_FOLDER, PLAY_IN_FOLDER, REPORTS_FOLDER and _runs. |
| def | `set_psse_bin` | 113 | PSSBIN folder of a PSS(R)E install; the Python folder is the matching `PSSPY<xy>` beside it. |
| def | `detect_psse_bin` | 121 | Newest PSS(R)E install that has a PSSPY folder for this Python (36.6 -> PSSPY314 for Python 3.14). |
| def | `default_save_dir` | 135 |  |
<!-- auto:end -->

## In context

The only place paths and defaults live ([[workspace-and-folders]], [[packaging]]).
