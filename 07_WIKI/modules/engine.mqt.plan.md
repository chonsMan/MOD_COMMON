---
type: module
module: engine.mqt.plan
area: app
source: MOD_PSSE\04_GUI_V1\engine\mqt\plan.py
source_sha: 4adf23612d77
updated: 2026-11-07
tags: [module, app]
---
# engine.mqt.plan

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\mqt\plan.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/mqt/plan.py)  ·  383 lines  ·  v1

> **Purpose:** MQT test plans: a region's tests and the operating points (cases) they run on, as data. Built-in plans are
> `plans\<region>.json`; each test's profile is a region workbook in settings.MQT_PROFILE_DIR
> (`MQT_PROFILES\<REGION>\*.xlsx`, its path in the plan relative to that folder) or rows held in the plan.
>
> **Notes:** Plan: `06_MARKDOWN\MQT_V2_Plan.md` sections 3-4 (step 1: plans; step 2: operating points). No psspy: the GUI
> reads plans too.
> Profile workbooks (engineer, 2026-11-05): the workbooks are the profiles. Each is read as it is, every time
> it's used (cached until the file changes): its first sheet's header row and rows, "Note" columns left out,
> values as text ("" for an empty cell). How each kind plays those rows is engine/mqt/suite.played. A workbook
> in a region's folder that no plan test names becomes a test of its own (kind from its columns and name), and
> a plan test whose workbook is gone is left out, so adding, renaming or removing a workbook there changes the
> region's tests. write_profile saves the MQT Profiles window's rows back into the workbook.
> Operating point: SCR (None = the case's own grid), P ("Pmax", "Pmin", "`<n>%`" of Pmax, or MW), Q ("Q0" = 0,
> "Qmax" / "Qmin" = the units at their limits, or MVAr), V (p.u. at the POM), DYR ("" = the run's), and
> needs_dyr (why the run's DYR won't do, e.g. no headroom: then a DYR must be given). resolve_op turns the P / Q
> words into numbers with the plant's Pmax / Pmin. A test with no operating point runs on the SAV as it is.
> resolve() lays a run's edited rows (`{"<region>/<test` id>": rows}) over the built-in ones; a test so changed
> has edited = True. Rows with no columns are the converted format the app used before 2026-11-05 (profile
> CSVs; old step configs and plan.json files still hold them). A run's plan is written to its plan.json
> (to_dict) and can be given back as v["plan"] (load); v["operating_points"] ({id: {field: value}}) changes a
> run's operating points.

**Imports:** [[engine.mqt.suite]], [[settings]]
**Imported by:** [[engine.mqt.case_store]], [[engine.mqt.runner]], [[engine.mqt.suite]], [[engine.registry]], [[gui.app]], [[gui.mqt_checklist]], [[gui.mqt_panel]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `Test` | 41 |  |
| class | `OperatingPoint` | 61 |  |
| class | `Plan` | 73 |  |
| def | `profile_path` | 83 |  |
| def | `_text` | 87 |  |
| def | `_header` | 95 | (index, [(column index, name)]) of the header: the first row with a value; Note columns left out. |
| def | `read_profile` | 104 | (columns, rows) of a profile workbook as it is: the first sheet's header and rows (Note columns left out), |
| def | `_cell` | 136 |  |
| def | `write_profile` | 146 | Write rows into the workbook's profile columns (its header and Note columns as they are), clearing the rows |
| def | `_natural` | 168 |  |
| def | `workbooks` | 172 | The region's profile workbooks ("`<REGION>/<file>`"), in natural order (5.1.9 before 5.1.10); Excel's ~$ lock |
| def | `roles` | 186 | What each workbook column holds: time, voltage, frequency, rf, xf, scr, pref, angle (None: not known). |
| def | `_varies` | 191 |  |
| def | `_auto_test` | 199 | A test for a workbook no plan test names: id / number / name from its file name, kind from its columns. |
| def | `rows_of` | 228 | The test's profile rows: its own, else its workbook's. |
| def | `columns_of` | 233 | The rows' columns: the test's own, else its workbook's (None: rows in the pre-2026-11-05 format). |
| def | `_test` | 243 |  |
| def | `_ops` | 253 |  |
| def | `builtin` | 257 | The region's built-in plan: `plans\<region>.json's` tests whose workbook is there (or that need none) and a test |
| def | `tests` | 281 | The region's built-in tests, in order ([] when it has none). |
| def | `find` | 286 |  |
| def | `key_of` | 290 | A run's edited-rows key of a test. |
| def | `resolve` | 295 | The region's tests with a run's edited rows ({key: rows}) laid over the built-in ones. |
| def | `load` | 304 | A run's plan: its own (v["plan"], as a run's plan.json) or the region's built-in one with its edited profiles, |
| def | `from_values` | 321 | A run's tests (load(v).tests). |
| def | `applies` | 329 | (True, "") when the test is for this plant, else (False, why). A storage plant is one that charges: its Plant |
| def | `to_dict` | 338 | The plan as plain data, every profile's rows and columns written out (a run's plan.json). |
| def | `_number` | 349 |  |
| def | `resolve_op` | 356 | The operating point's targets: {"P0" MW, "q_target" None / "lag" / "lead", "Q0" MVAr, "V0" p.u., "scr"}. |
| def | `case_folder` | 375 | An operating point's case step in a run: `<run>\00_case_<op` id>. |
| def | `ops_used` | 380 | Ids of the operating points the given tests run on, in test order (tests not built yet left out). |
<!-- auto:end -->

## In context

[[mqt-plans-and-operating-points]] and [[mqt-profile-workbooks]]: plans as data, no psspy.
