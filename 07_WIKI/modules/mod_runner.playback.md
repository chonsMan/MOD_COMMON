---
type: module
module: mod_runner.playback
area: shared
source: MOD_COMMON\mod_runner\playback.py
source_sha: 28d77c8715ba
updated: 2026-11-06
tags: [module, shared]
---
# mod_runner.playback

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\playback.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/playback.py)  ·  67 lines  ·  v1 (shared)

> **Purpose:** Grid playback profiles for the Vreg / Freg Step tests: read one from Excel or build a single step
>
> **Notes:** Simulator-free (shared by the PSLF and PSS(R)E Test Runners). Each app writes the profile in its own format
> (PSLF gencls "plyfil" .txt, PSS(R)E PLBVF1 .plb). Plan: `MOD_PSLF\06_MARKDOWN\completed\Grid_Playback_Plan.md`.
> A profile is a list of (time [s], value) points; signal "v" = voltage, "f" = frequency.
> Excel layout: first sheet, header row, columns Time and Voltage (or Frequency).
> Voltage:   median &lt; 2 -> p.u., otherwise kV
> Frequency: median > 2 -> Hz,   otherwise p.u.

**Imports:** nothing in the wiki
**Imported by:** [[engine.playback]], [[gui.test_form]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `profile_unit` | 20 | Unit of a profile's values, from their median (same rule as play_in.voltage_is_pu). |
| def | `read_excel` | 28 | (rows, unit, notes) from the first sheet of an Excel profile. Raises ValueError on anything unusable. |
| def | `hold_to` | 58 | Extend a profile with its last value out to t_end (playback past the last sample is undefined). |
| def | `step_rows` | 65 | (time, value) points of a single step: flat at `initial`, then `final` from t_step to t_end. |
<!-- auto:end -->

## In context

Vreg / Freg profiles from Excel or a step ([[plbvf1-playback]]).
