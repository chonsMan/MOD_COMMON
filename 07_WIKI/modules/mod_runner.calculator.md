---
type: module
module: mod_runner.calculator
area: shared
source: MOD_COMMON\mod_runner\calculator.py
source_sha: fc0af7ef7028
updated: 2026-11-06
tags: [module, shared]
---
# mod_runner.calculator

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\calculator.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/calculator.py)  ·  138 lines  ·  v1 (shared; from MOD_PSSE 04_GUI_V1 engine/calculator.py)

> **Purpose:** The Calculator window's math: droop bands, plant Q limits, Kc, ddn/dup, step-test conditions, tie-line X,
> Vref and the state estimation operating points. Formulas from the IBR Test Tool's MOD tab
> (`MOD_PSSE\06_MARKDOWN\completed\Calculator.md`).
>
> **Notes:** Simulator-free, no tkinter. compute() takes the window's inputs and returns every variable and output; a value
> that can't be worked out yet (missing input, division by zero) is None.
> Every MVA base is the plant controller's (each app's PpcInfo.mva).
> Step tests: Initial = mean of the first IC_WINDOW seconds (play_in.compute_initial_conditions), Final = mean
> of the last IC_WINDOW seconds. Their p.u. values divide by V Base whatever the Droop Base (as IBR does).

**Imports:** [[mod_runner.play_in]]
**Imported by:** [[mod_runner.gui.calculator]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_ok` | 24 |  |
| def | `_div` | 28 |  |
| def | `band` | 32 | Droop band around the setpoint (voltage in kV or frequency in Hz). The droop % and every p.u. value are on the |
| def | `final_values` | 45 | (V, Q) = mean of the last `window` seconds of a play-in (at least min_samples rows), in the file's units. |
| def | `step_conditions` | 56 | Initial / final Vreg (kV) and Qbr (MVAr) of a volt-step play-in. Returns ({"initial": (V, Q), "final": ...}, |
| def | `compute` | 67 | v: the window's inputs (floats or None, see calculator window). steps: {"up"/"down": step_conditions result}. |
| def | `sig4` | 131 | 4 significant figures ('' for None), as the IBR Test Tool shows them. |
<!-- auto:end -->

## In context

[[calculator]] math (shared, [[mod_runner-package]]).
