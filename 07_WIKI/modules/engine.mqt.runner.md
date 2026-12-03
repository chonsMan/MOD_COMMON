---
type: module
module: engine.mqt.runner
area: app
source: MOD_PSSE\04_GUI_V1\engine\mqt\runner.py
source_sha: a9be060c1506
updated: 2026-12-04
tags: [module, app]
---
# engine.mqt.runner

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\mqt\runner.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/mqt/runner.py)  ·  302 lines  ·  v1

> **Purpose:** MQT suite: the selected tests, one subfolder each, each on its own solved case (MISO) or the loaded SAV;
> and Build Cases (build: the ticked tests' missing cases, MISO)
>
> **Notes:** Plan: `06_MARKDOWN\completed\MQT_Tests_Plan.md` (section 3), `06_MARKDOWN\MQT_V2_Plan.md` (steps 1-2, section 13).
> `<run>\config.json`, meta.json, log.txt, mqt_summary.json, plan.json (the plan as run, rows written out)
> `<run>\00_case`             the loaded SAV read ("Find POM buses", read only): slack ZSORCE, POM P / Q / V
> `<run>\NN_<test` id>      each a normal run folder (an mqt_step) with its own config.json / meta.json / log.txt
> NN is the test's place in the plan, whatever is selected. Each step runs in its own worker process,
> as a PRC step does (engine/prc/runner.py, whose _step / _skip are used here).
> Cases (engineer 2026-11-07, section 13): in a plan that uses SCRs (MISO) each test runs on its operating
> point's case at its row's SCR (engine/mqt/case_store.py: P / Q from the MFO; v["test_scrs"], default the
> BPM's), found in `01_MODELS\_se_cases` by its summary. A run with a ticked test's case missing stops before any
> step ("Build Cases first"). Build Cases is its own run (registry "mqt_cases", build()):
> `<run>\00_case`               the loaded SAV read (its POM branch)
> `<run>\NN_se_<P>_<Q>`          one State Estimation per missing P / Q for all its SCRs (+ flat run each)
> Other regions: every test on the loaded SAV as it is. No warnings (engineer, 2026-11-07).
> The point's DYR (e.g. no headroom), if given, replaces the run's. The automatic cases (engine/mqt/cases.py,
> `_runs\_mqt_cases`) were removed 2026-11-06 (section 13 step (d)). A test whose kind isn't built yet is skipped
> with the reason; a failed step doesn't stop the run.
> The plan is the region's (engine/mqt/plan.py: its tests on the region's profile workbooks) with a run's
> edited rows (v["profiles"], `{"<region>/<test` id>": rows}) laid over, or the run's own (v["plan"], a plan.json); the run's
> operating point changes are v["operating_points"]. The plant's Pmax / Pmin (MW) give the P words; MFO blank
> = Pmax.
> Each step's config carries its test (suite.step_test): a playback / Pref / SCR step its rows as
> profile_rows (and the workbook's profile_columns), a flat / fault step its values; profile_edited when the
> rows were edited. A test whose profile won't play
> (a workbook time out of order, say) is skipped with why.
> POI (MQT v2 plan section 6.3): v["poi_bus"] / ["poi_to"] / ["poi_ck"] go to every step (blank bus = the
> slack's bus and its one line, suite.poi_branch); one not in the loaded SAV stops the run at 00_case, naming
> it. v["overlays_file"] (optional; default settings.MQT_OVERLAYS_FILE) and v["mqt_overlay"] (the sources
> ticked on the form; none = no overlay) go to every step for its plot.png, with v["plot_start"] (the form's
> Start: every plot from that time, engineer 2026-12-03).

**Imports:** [[engine.mqt.case_store]], [[engine.mqt.match]], [[engine.mqt.plan]], [[engine.mqt.suite]], [[engine.prc.runner]], [[engine.psse_session]], [[engine.registry]], [[engine.run_test]], [[settings]]
**Imported by:** [[engine.run_test]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_selected` | 49 | Test ids from the form: a list, or comma-separated text. |
| def | `_mfo` | 57 |  |
| def | `_poi` | 61 | The form's POI (MQT v2 plan section 6.3; blank bus = the slack's, engine/mqt/suite.poi_branch). |
| def | `_step_config` | 66 |  |
| def | `_se_config` | 89 | A State Estimation step for one P / Q at all its SCRs (engine/se_cases.py: one SAV per SCR, flat run each). |
| def | `_build_cases` | 101 | The missing cases: one State Estimation per P / Q / V (all its SCRs) into _se_cases. Each case gets its "sav", |
| def | `_read_case` | 137 | 00_case: the loaded SAV's slack ZSORCE and POM P / Q / V ("Find POM buses", read only), kept in the |
| def | `_inputs` | 156 |  |
| def | `_pom` | 183 | (from, to, ck, regulated bus) for the State Estimation: Advanced's POM, else the loaded SAV's. |
| def | `build` | 192 | Build Cases: the ticked tests' cases not in _se_cases yet (engineer, 2026-11-07). |
| def | `run` | 217 |  |
<!-- auto:end -->

## In context

The [[mqt]] suite: `00_case` reads the loaded SAV, then one worker per test, MISO on its own case
([[engine.mqt.case_store]]; `run` stops before any step when one is missing), PJM / SRP on the loaded SAV. Writes
`mqt_summary.json`. `build` (registry `mqt_cases`, the Build Cases button, 2026-11-07): `00_case` for the POM, then one
[[state-estimation-test]] step per missing P / Q for all its SCRs (`NN_se_<P>_<Q>`), `cases_summary.json`. The
automatic cases ([[mqt-kept-cases]]) were removed 2026-11-06.
