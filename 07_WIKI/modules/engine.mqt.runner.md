---
type: module
module: engine.mqt.runner
area: app
source: MOD_PSSE\04_GUI_V1\engine\mqt\runner.py
source_sha: 0dff400d4ef0
updated: 2026-11-06
tags: [module, app]
---
# engine.mqt.runner

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\mqt\runner.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/mqt/runner.py)  ·  231 lines  ·  v1

> **Purpose:** MQT suite: the cases of the operating points the selected tests run on, then the tests, one subfolder each
>
> **Notes:** Plan: `06_MARKDOWN\completed\MQT_Tests_Plan.md` (section 3), `06_MARKDOWN\MQT_V2_Plan.md` (steps 1-2).
> `<run>\config.json`, meta.json, log.txt, mqt_summary.json, plan.json (the plan as run, rows written out)
> `<run>\00_case_<op` id>   an operating point's case (an mqt_case step: engine/mqt/cases.py, case.sav)
> `<run>\NN_<test` id>      each a normal run folder (an mqt_step) with its own config.json / meta.json / log.txt
> NN is the test's place in the plan, whatever is selected. Each step runs in its own worker process,
> as a PRC step does (engine/prc/runner.py, whose _step / _skip are used here). A test with an operating point
> runs on its case (and the point's DYR, else the run's); one without runs on the SAV as it is. Cases are kept
> per base SAV (`_runs\_mqt_cases`, cases.py) and reused unless v["rebuild_cases"]; an SCR's ZSORCE comes from
> the MQT SCR rule (MFO and X/R). A test whose kind isn't built yet is skipped with the reason; a failed step doesn't stop the run, and a failed case skips
> only its tests.
> The plan is the region's (engine/mqt/plan.py: its tests on the region's profile workbooks) with a run's
> edited rows (v["profiles"], `{"<region>/<test` id>": rows}) laid over, or the run's own (v["plan"], a plan.json); the run's
> operating point changes are v["operating_points"]. The plant's Pmax / Pmin (MW) give the P words; MFO blank
> = Pmax.
> Each step's config carries its test (suite.step_test): a playback / Pref / SCR step its rows as
> profile_rows (and the workbook's profile_columns), a flat / fault step its values; profile_edited when the
> rows were edited. A test whose profile won't play (a workbook time out of order, say) is skipped with why.

**Imports:** [[engine.mqt.cases]], [[engine.mqt.match]], [[engine.mqt.plan]], [[engine.mqt.suite]], [[engine.prc.runner]], [[engine.psse_session]], [[engine.registry]], [[engine.run_test]], [[settings]]
**Imported by:** [[engine.run_test]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_selected` | 37 | Test ids from the form: a list, or comma-separated text. |
| def | `_mfo` | 45 |  |
| def | `_step_config` | 49 |  |
| def | `_case_config` | 68 |  |
| def | `_read_case` | 78 | 00_case: the loaded SAV's slack ZSORCE and POM P / Q / V ("Find POM buses", read only) for the expected-case |
| def | `run` | 96 |  |
<!-- auto:end -->

## In context

The [[mqt]] suite: cases first, then one worker per test; writes `mqt_summary.json`.
