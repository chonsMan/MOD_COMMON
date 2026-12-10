---
type: module
module: mod_runner.play_in
area: shared
source: MOD_COMMON\mod_runner\play_in.py
source_sha: 68383396b1bd
updated: 2026-11-06
tags: [module, shared]
---
# mod_runner.play_in

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\play_in.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/play_in.py)  ·  332 lines  ·  v1 (shared; from MOD_PSLF 04_GUI_V3 play_in.py v3)

> **Purpose:** Load and validate play-in (measured) CSVs and compute initial conditions from them
>
> **Notes:** Simulator-free (shared by the PSLF and PSS(R)E Test Runners), so the GUI can validate a file and
> preview initial conditions as soon as it is picked.
> Expected columns: Time [s], Voltage [kV or p.u.], Reactive Power [MVAr], Real Power [MW], Frequency [Hz]
> Initial conditions (V0/P0/Q0) = average of the first ic_window seconds (default 3 s):
> a. window t0 &lt;= t &lt; t0 + ic_window     (t0 = first time in the file, may be negative)
> b. fewer than min_samples inside?     use the first min_samples rows instead (coarse data), and say so
> c. V/P/Q moves past a fixed threshold inside the window?  end the window just before it
> d. nothing left?                      error (never average across a step)
> e. Voltage median &lt; 2                 -> p.u., otherwise kV

**Imports:** nothing in the wiki
**Imported by:** [[engine.initial_conditions]], [[engine.run_test]], [[gui.app]], [[gui.test_form]], [[mod_runner.calculator]], [[mod_runner.gui.calculator]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `PlayInCheck` | 35 |  |
| def | `load` | 50 |  |
| def | `validate` | 54 | Check a play-in CSV has the columns a test needs, plus a few sanity checks. |
| def | `parse_step_from_name` | 96 | 'MOD026_FrefDN_(60 to 59.664 Hz).csv' -> (60.0, 59.664, 'Hz'); '(166_to_167.5)' -> (166.0, 167.5, ''). |
| def | `voltage_is_pu` | 109 | Voltage median &lt; 2 means the column is in p.u.; otherwise kV. |
| def | `voltage_pu` | 115 | Play-in Voltage as p.u. whatever unit the file uses (numpy array). |
| class | `InitialConditions` | 122 |  |
| def | `_thresholds` | 162 |  |
| def | `detect_step` | 169 | First (time, column) where V, P or Q moves past its threshold from the starting level, else (None, None). |
| def | `_slopes` | 212 |  |
| def | `_break_fit` | 217 | Sample time tk that best fits x ~ a + b t + c [t >= tk] + d max(0, t - tk) (least squares). |
| def | `find_step_time` | 229 | (time, signal) where the measured step starts (the last sample before it moves), from the first of `signals` |
| def | `compute_initial_conditions` | 285 | V0/P0/Q0 from the start of a play-in, following rules a-e at the top of this file. |
<!-- auto:end -->

## In context

Play-in CSVs and initial conditions ([[play-in-initialization]]).
