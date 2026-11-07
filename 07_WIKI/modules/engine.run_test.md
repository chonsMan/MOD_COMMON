---
type: module
module: engine.run_test
area: app
source: MOD_PSSE\04_GUI_V1\engine\run_test.py
source_sha: 9ef19e41e6bf
updated: 2026-11-06
tags: [module, app]
---
# engine.run_test

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\run_test.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/run_test.py)  ·  552 lines  ·  v1 (shared pipeline from MOD_FlatStart / MOD_026_* / MOD_027_* v1 scripts)

> **Purpose:** Run one test end-to-end and write a self-contained run folder
>
> **Notes:** Run folder: `02_WRK_DIR\_runs\<YYYYmmdd_HHMMSS>_<test>_<case>\`
> config.json      inputs exactly as run
> log.txt          everything printed, PSS(R)E's own output included (written by run_worker.py)
> results.csv      time + V/P/Q/F at the POC and for every online unit (same columns for every test)
> meta.json        PPC info, units, channel map, playback, play-in initialization, t=0 check, status
> initialized.sav  case state-estimated to the play-in (when "Initialize from play-in" is on)
> vreg.plb / freg.plb + `<dyr>_playback.dyr`   generated grid step (Vreg / Freg tests)
> ffwd.plb + `<dyr>_playback.dyr`   Vref / Fref Step with Feed forward: copy of the form's .plb
> tie_lines.sav    Vreg Step: case with the POC-slack lines set to the form's R/X/B
> run.out          PSS(R)E channel output file
> plot.png         report-size test figure (POC vs measured); units.png  every online unit + POC
> channels.csv     every channel recorded (raw PSS(R)E units) + channels.json describing each column
> Pipeline: case -> fnsl -> (playback DYR) -> cong/ordr/fact/tysl -> dyre_new -> detect PPC -> channels ->
> strt_2 -> run to t_step -> step -> run to t_stop -> read the .out. 01_MODELS is never written to.
> MQT steps also take the fault path (3-phase, or 1-phase L-G from the case's sequence data), the Pref path
> (Plant_ref written at each profile time) and the SCR path (the slack's ZSORCE set at each profile time), see
> engine/mqt/suite.py.

**Imports:** [[engine.disturbances]], [[engine.initial_conditions]], [[engine.lag_tap_guard]], [[engine.mqt.cases]], [[engine.mqt.plots]], [[engine.mqt.runner]], [[engine.mqt.suite]], [[engine.network]], [[engine.plant_tools]], [[engine.playback]], [[engine.prc.plots]], [[engine.prc.runner]], [[engine.prc.suite]], [[engine.psse_session]], [[engine.registry]], [[engine.se_cases]], [[engine.state_estimation]], [[mod_runner.play_in]], [[mod_runner.plotting.plots]], [[settings]]
**Imported by:** [[engine.mqt.runner]], [[engine.prc.runner]], [[run_worker]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `make_run_dir` | 48 |  |
| def | `resolve` | 66 | Bare file names are looked up in the given folder; absolute paths are used as-is. |
| def | `_write_json` | 73 |  |
| def | `_check` | 79 |  |
| def | `_load` | 84 | case -> solve -> (playback DYR) -> convert -> dyre_new -> PPC + units. Returns (info, units, f_base, sbase). |
| def | `_play_in_ic` | 144 |  |
| def | `_ic_check` | 150 | Model POC at t=0 vs the play-in targets: shows whether the case actually starts where the play-in does. |
| def | `_write_inspect_files` | 165 | Inspect Case: a copy of the DYR and open_case.py (File > Run Automation File in PSS(R)E loads both). |
| def | `_check_pref` | 180 | MQT Pref runs on one controller, not HPLNTDU (plan decision 16). Warns when REPCA1's power control is off. |
| def | `_run_steps` | 192 | MQT Pref / SCR (as the IBR tool): run to each row's time and apply(value) when the value changes. |
| def | `_run_dynamic` | 205 |  |
| def | `_save_plot` | 366 |  |
| def | `_ctrl_mode` | 384 | WMOD for the form's "ctrl_mode". A config saved before the option existed ran WMOD 3, so it reproduces. |
| def | `_run_state_estimation` | 394 | State Estimation test: the SE, then (engine/se_cases.py, MQT v2 plan section 13) the case at each SCR of the list, |
| def | `_stage_state_estimation` | 454 | State Estimation form: POM branch, bus table and MPT tap issues of the picked SAV (sent to the GUI as an |
| def | `_case_facts` | 478 | What the MQT form compares with a test's expected case (engine/mqt/match.py): the slack's MBASE / ZSORCE and |
| def | `execute` | 497 | Run config = {"test": `<key>`, "values": {...}} into run_dir. Returns a process exit code. |
<!-- auto:end -->

## In context

One run end to end ([[run-pipeline]], [[run-folder]]).
