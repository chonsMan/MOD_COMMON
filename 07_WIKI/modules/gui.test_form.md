---
type: module
module: gui.test_form
area: app
source: MOD_PSSE\04_GUI_V1\gui\test_form.py
source_sha: 89217989b019
updated: 2026-12-04
tags: [module, app]
---
# gui.test_form

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\test_form.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/test_form.py)  ·  695 lines  ·  v1 (from the PSLF GUI, 04_GUI_V3)

> **Purpose:** Input form generated from engine.registry (file pickers, numeric fields, choices, advanced options),
> with a live preview of the play-in initial conditions and a "Targets from play-in" helper for the
> State Estimation test. Fields with show_if (Vreg/Freg playback source) are hidden unless it matches.
> A "tests" field (MQT) is the checklist of gui/mqt_checklist.py; while it has nothing to run, ready() is False
> (the app greys Run). A "poi" field (MQT, inline: on Region's row since 2026-12-03) is bus / to bus / circuit
> (engineer, 2026-11-11): filled with the slack's bus and its one line when the SAV is read, unless the engineer
> typed another; a cleared bus gets the default back; where it came from is its hover text. An "overlay" field
> (MQT) is the PSCAD / TSAT ticks, Files… and Start (engineer, 2026-11-12 / 2026-12-03; values mqt_overlay =
> the ticked sources, plot_start = s every plot starts at), its hint how many of the region's tests have a file.

**Imports:** [[engine.mqt.case_store]], [[engine.playback]], [[engine.registry]], [[gui.mqt_checklist]], [[gui.theme]], [[mod_runner.gui.popout]], [[mod_runner.play_in]], [[mod_runner.playback]], [[settings]]
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `TestForm` | 46 |  |
<!-- auto:end -->

## In context

The form generated from the registry ([[registry-driven-tests]], [[play-in-initialization]]).
