---
type: module
module: mod_runner.gui.calculator
area: shared
source: MOD_COMMON\mod_runner\gui\calculator.py
source_sha: bcbda39b0ceb
updated: 2026-11-06
tags: [module, shared]
---
# mod_runner.gui.calculator

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\gui\calculator.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/gui/calculator.py)  ·  517 lines  ·  v2 (shared; from MOD_PSSE 04_GUI_V1 gui/calculator.py)

> **Purpose:** The Calculator window (toolbar button): plant-controller parameters. A header with the plant controller and
> the plant values both calculators use, then three tabs:
> AVR Calculator  voltage droop band, Kc, volt step tests (Vreg / Qbr, tie-line X, Vref), SE operating points
> PFR Calculator  frequency droop band, ddn / dup
> Equations       every formula, typeset with matplotlib mathtext (rendered the first time the tab opens)
> Math in mod_runner/calculator.py; plan and decisions in `MOD_PSSE\06_MARKDOWN\completed\Calculator.md`.
>
> **Notes:** Read-only: nothing here changes the form, the SAV or the dynamics file, and nothing touches the simulator.
> The MVA base is always the plant controller's, read from the last Inspect Case (meta.json "ppc": its
> "instances", or the PPC's own "mva"); so is F Base. V Base starts at the PPC's base kV and can be edited.
> Uses the app's settings (INSPECT_DIR, PLAY_IN_DIR) and gui.theme, like runs_panel. The "Plant controller
> MVA base" equations differ per simulator: the app passes them (mva_equations).
> Inputs are remembered in user_settings.json under "calculator".

**Imports:** [[gui.theme]], [[mod_runner.calculator]], [[mod_runner.play_in]], [[settings]]
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `latest_inspect` | 95 | meta.json of the newest Inspect Case folder (with "_sav": the case it inspected), or None. |
| def | `controllers` | 115 | The plant controllers with an MVA base: PSS(R)E lists every instance, PSLF has one PPC. |
| class | `CalculatorWindow` | 125 |  |
<!-- auto:end -->

## In context

[[calculator]] window (shared, [[mod_runner-package]]).
