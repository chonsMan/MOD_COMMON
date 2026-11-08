---
type: module
module: gui.app
area: app
source: MOD_PSSE\04_GUI_V1\gui\app.py
source_sha: d12d00da6b71
updated: 2026-11-07
tags: [module, app]
---
# gui.app

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\app.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/app.py)  ·  880 lines  ·  v1 (from the PSLF GUI, 04_GUI_V3)

> **Purpose:** Main Tkinter window. Builds the form from engine.registry, launches one worker process per run
> (run_worker.py), streams its log (PSS(R)E's own output included), and plots the results.
>
> **Notes:** The GUI process never imports psspy. One run at a time. Workers are tied to the GUI's lifetime
> (mod_runner/gui/proc_guard.py), so a worker can't outlive a crashed or killed GUI.
> Inspect Case runs headless; "Open in PSS(R)E" then starts PSS(R)E in the inspect folder, which holds the
> solved case, the DYR and open_case.py (which loads the original SAV, e.g. in 01_MODELS).
> A PRC-029-1 or MQT run is one folder with a subfolder per step: Show/Units/Channels on it open the PRC or
> MQT tab (gui/prc_panel.py, gui/mqt_panel.py, both gui/step_panel.py), which shows each step like any other run.
> The Buses tab beside the Plot lists the State Estimation SAV's buses (gui/bus_panel.py, from se_stage).
> A build without MOD (settings.WITH_MOD False) has no Calculator: mod_runner/gui/calculator.py isn't even
> bundled.
> PRC Profiles (toolbar): mod_runner/gui/profile_editor.py; edited profiles are kept in user_settings.json
> "prc_profiles" and go into each PRC-029-1 run's config as "profiles". MQT Profiles: the same window with
> the region workbooks (settings.MQT_PROFILE_DIR, engine/mqt/plan.py) as they are; Save writes the workbooks,
> so nothing is kept in user_settings.json and a run reads them as they are then.

**Imports:** [[engine.diagram]], [[engine.legend]], [[engine.mqt.case_store]], [[engine.mqt.plan]], [[engine.mqt.plots]], [[engine.mqt.suite]], [[engine.prc.plots]], [[engine.prc.suite]], [[engine.psse_session]], [[engine.registry]], [[gui.bus_panel]], [[gui.channel_panel]], [[gui.log_panel]], [[gui.mqt_case_window]], [[gui.mqt_panel]], [[gui.prc_panel]], [[gui.settings_dialog]], [[gui.test_form]], [[gui.theme]], [[mod_runner.gui.calculator]], [[mod_runner.gui.plot_panel]], [[mod_runner.gui.proc_guard]], [[mod_runner.gui.profile_editor]], [[mod_runner.gui.runs_panel]], [[mod_runner.play_in]], [[mod_runner.plotting.plots]], [[mod_runner.prc.report]], [[settings]]
**Imported by:** [[run_gui]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `App` | 56 |  |
| def | `main` | 879 |  |
<!-- auto:end -->

## In context

Main window; launches workers and shows results ([[two-process-architecture]], [[run-the-gui]]).
