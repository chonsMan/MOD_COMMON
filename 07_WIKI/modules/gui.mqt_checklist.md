---
type: module
module: gui.mqt_checklist
area: app
source: MOD_PSSE\04_GUI_V1\gui\mqt_checklist.py
source_sha: c7fdbdead715
updated: 2026-11-06
tags: [module, app]
---
# gui.mqt_checklist

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\mqt_checklist.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/mqt_checklist.py)  ·  224 lines  ·  v1

> **Purpose:** The MQT form's test list (Field kind "tests"): the region's tests in order, each with its number, name,
> operating point (if any) and simulated length, ticked to run, in test-number order (plan.builtin). Tests
> not built yet are greyed with the reason.
>
> **Notes:** Plan: `06_MARKDOWN\completed\MQT_Tests_Plan.md` section 5.1. The ticks are kept per region in one StringVar (JSON
> {region: [test ids]}), so the remembered form inputs (user_settings.json) keep each region's selection; a
> region seen for the first time has every built test ticked. The list scrolls; it is LIST_HEIGHT tall
> and grows into the form pane's spare height (fit, called by the form).
> The loaded SAV (MQT v2 plan section 13, engineer 2026-11-06): the form passes its slack ZSORCE and POM P / Q / V
> (set_case, from the "Find POM buses" read) and the plant's MFO / Pmax / Pmin (context); the line above the
> list describes the case, and a ticked test whose expected case (its operating point) differs is marked
> "≠ SCR, Q" (engine/mqt/match.py). Only a mark: any test can still run. "Matching" ticks the tests it fits.

**Imports:** [[engine.mqt.match]], [[engine.mqt.plan]], [[engine.mqt.suite]], [[gui.theme]]
**Imported by:** [[gui.test_form]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_parse` | 27 |  |
| class | `TestChecklist` | 35 |  |
<!-- auto:end -->

## In context

The MQT test list on the form; reports kinds for `show_if` ([[registry-driven-tests]], [[mqt]]).
