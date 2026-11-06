---
type: module
module: engine.prc.suite
area: app
source: MOD_PSSE\04_GUI_V1\engine\prc\suite.py
source_sha: 5860cb90d720
updated: 2026-11-06
tags: [module, app]
---
# engine.prc.suite

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\prc\suite.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/prc/suite.py)  ·  174 lines  ·  v1

> **Purpose:** PRC-029-1: the steps of a run, the profiles (CSV -> .plb) and the DYR for one test step
>
> **Notes:** Plan: `06_MARKDOWN\PRC029_Tests_Plan.md`. Imports no psspy (psspy is passed in to prepare / set_timestep).
> Simulation rules from the IBR Test Tool's PRC0291Runner: every GENCLS commented out, FRQ* relays commented
> out for the voltage tests, PLBVF1 at the slack, slack V outside 0.85-1.15 p.u. aborts, DELT 0.002 s, at most
> PRC_MAX_SAMPLES recorded samples.
> Profiles (`profiles\*.csv`): time, voltage (p.u.), frequency (Hz); "V0" = the case's slack source voltage (behind ZSORCE)
> rounded to 4 places. Values are copied to the .plb as written, so the .plb matches the IBR one, except the
> HVRT / LVRT voltage edges (0.1 ms here, 2 ms in the IBR workbooks; see the profile headers).
> A profile edited in the PRC Profiles window (mod_runner/gui/profile_editor.py) comes in as the step's
> profile_rows and is played instead of the CSV.

**Imports:** [[engine.playback]], [[engine.psse_session]], [[settings]]
**Imported by:** [[engine.mqt.suite]], [[engine.prc.plots]], [[engine.prc.runner]], [[engine.registry]], [[engine.run_test]], [[gui.app]], [[gui.prc_panel]], [[mod_runner.prc.report]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `profile_file` | 38 |  |
| def | `read_profile` | 53 | [(time, voltage, frequency)] as written in the CSV (strings; voltage may be "V0"). |
| def | `check_rows` | 66 | Raise ValueError unless rows are PLB breakpoints: time, voltage (p.u. or V0), frequency; times in order. |
| def | `builtin_rows` | 82 |  |
| def | `last_change` | 86 | Time [s] of the profile's last change of level (0 for a flat profile). |
| def | `preview` | 91 | Breakpoints as played with V0 = 1.0 p.u., held a little past the last one (PRC Profiles window). |
| def | `write_profile` | 98 | V0 filled in -> `<run>\profile.csv` (as played) and `<run>\<name>.plb`. src names the profile. Returns (plb path, |
| def | `_comment_records` | 112 | Copy the DYR with every GENCLS but the slack's (write_playback_dyr does that one) and, for a voltage test, |
| def | `prepare` | 130 | PRC test step: profile + .plb from the slack's source voltage (slack_source_v), and `<run>\<dyr>_prc.dyr` with PLBVF1 at the slack. |
| def | `set_timestep` | 164 | DELT = settings.PRC_DELT. Call after dyre_new, before strt_2. |
| def | `plot_interval` | 172 | Steps between recorded samples, so a run records at most settings.PRC_MAX_SAMPLES samples. |
<!-- auto:end -->

## In context

PRC steps, CSV profiles -> `.plb`, the DYR rules from the IBR runner ([[prc-029-1]]).
