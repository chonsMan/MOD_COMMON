---
type: module
module: gui.mqt_checklist
area: app
source: MOD_PSSE\04_GUI_V1\gui\mqt_checklist.py
source_sha: f3bcadcdbd8a
updated: 2026-12-04
tags: [module, app]
---
# gui.mqt_checklist

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\mqt_checklist.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/mqt_checklist.py)  ·  370 lines  ·  v1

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
> list describes the case. No warnings (engineer, 2026-11-07: one case per run, so most tests would always be
> marked). Group buttons (a plan that uses SCRs, MISO: "SCR 3", "SCR 20", "SCR X"; engineer 2026-11-07) tick
> that group's tests and untick the rest (each test runs on its own case at its SCR; the loaded case's P / Q isn't
> checked, engineer 2026-11-07); then tick / untick freely.
> Cases (MISO, engineer 2026-11-07 / -08; engine/mqt/case_store.py): each test row has an SCR box (default the
> BPM's: 3, the SCR test's 20, X where the BPM says N/A; BASE = the loaded SAV as it is, X = the Build Cases
> window's SCR X; 3, 1000 and any SCR with a case listed, or type another) and the case in
> `01_MODELS\_se_cases` it lines up with at that SCR, or "no case", on a second line under the test's name (the
> case names need the width; engineer, 2026-12-03). The rows' SCRs are kept in the value JSON
> under "_scr" ({region: {test id: SCR}}) and go to the run as test_scrs. Build Cases (on_build, the app's)
> makes the ticked tests' missing cases; Run is blocked while one is missing.
> A test for one kind of plant only (plan "plant": "bess", e.g. MISO's Pmin tests) is greyed with the reason while
> the form's Resource type isn't a storage one (plan.applies); its tick is remembered for when it applies.

**Imports:** [[engine.mqt.case_store]], [[engine.mqt.match]], [[engine.mqt.plan]], [[engine.mqt.suite]], [[gui.theme]]
**Imported by:** [[gui.test_form]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_parse` | 40 |  |
| class | `TestChecklist` | 48 |  |
<!-- auto:end -->

## In context

The MQT test list on the form; reports kinds for `show_if` ([[registry-driven-tests]], [[mqt]]). MISO rows
(2026-11-07): an SCR box (default the BPM's; the SCRs with a case listed) and the case the row lines up with
([[engine.mqt.case_store]] `lineup`), the Build Cases button, SCR 3 / SCR 20 / SCR X group buttons.
