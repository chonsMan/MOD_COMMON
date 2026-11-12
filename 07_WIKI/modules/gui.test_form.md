---
type: module
module: gui.test_form
area: app
source: MOD_PSSE\04_GUI_V1\gui\test_form.py
source_sha: 7636a4d52a66
updated: 2026-11-11
tags: [module, app]
---
# gui.test_form

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\test_form.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/test_form.py)  ·  516 lines  ·  v1 (from the PSLF GUI, 04_GUI_V3)

> **Purpose:** Input form generated from engine.registry (file pickers, numeric fields, choices, advanced options),
> with a live preview of the play-in initial conditions and a "Targets from play-in" helper for the
> State Estimation test. Fields with show_if (Vreg/Freg playback source) are hidden unless it matches.
> A "tests" field (MQT) is the checklist of gui/mqt_checklist.py; while it has nothing to run, ready() is False
> (the app greys Run).

**Imports:** [[engine.mqt.case_store]], [[engine.playback]], [[engine.registry]], [[gui.mqt_checklist]], [[gui.theme]], [[mod_runner.play_in]], [[mod_runner.playback]], [[settings]]
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `TestForm` | 38 |  |
<!-- auto:end -->

## In context

The form generated from the registry ([[registry-driven-tests]], [[play-in-initialization]]).
