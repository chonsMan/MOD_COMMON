---
type: module
module: gui.mqt_checklist
area: app
source: MOD_PSSE\04_GUI_V1\gui\mqt_checklist.py
source_sha: efdccf3fced8
updated: 2026-11-06
tags: [module, app]
---
# gui.mqt_checklist

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\mqt_checklist.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/mqt_checklist.py)  ·  164 lines  ·  v1

> **Purpose:** The MQT form's test list (Field kind "tests"): the region's tests in order, each with its number, name,
> operating point (if any) and simulated length, ticked to run, in test-number order (plan.builtin). Tests
> not built yet are greyed with the reason.
>
> **Notes:** Plan: `06_MARKDOWN\completed\MQT_Tests_Plan.md` section 5.1. The ticks are kept per region in one StringVar (JSON
> {region: [test ids]}), so the remembered form inputs (user_settings.json) keep each region's selection; a
> region seen for the first time has every built test ticked. The list scrolls; it is LIST_HEIGHT tall
> and grows into the form pane's spare height (fit, called by the form).

**Imports:** [[engine.mqt.plan]], [[engine.mqt.suite]], [[gui.theme]]
**Imported by:** [[gui.test_form]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_parse` | 23 |  |
| class | `TestChecklist` | 31 |  |
<!-- auto:end -->

## In context

The MQT test list on the form; reports kinds for `show_if` ([[registry-driven-tests]], [[mqt]]).
