---
type: module
module: engine.mqt.plan
area: app
source: MOD_PSSE\04_GUI_V1\engine\mqt\plan.py
source_sha: 3b49512a491a
updated: 2026-12-02
tags: [module, app]
---
# engine.mqt.plan

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\mqt\plan.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/mqt/plan.py)  ·  439 lines  ·  v1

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
> region's tests. write_profile writes rows into the workbook (the MQT Profiles window's Overwrite Excel).
> Edits (engineer, 2026-11-11): rows changed in the MQT Profiles window are kept per user, not in the
> workbook: `{"<REGION>/<file>`": {"columns", "rows", "base"}} (user_settings.json "mqt_profiles"; a run's
> v["profile_edits"]), given to set_edits. builtin() plays an edit's rows instead of its workbook's (the
> test has edited = True) while the workbook is still as it was when the edit was made (its header =
> columns, its rows = base); a workbook changed since then wins, and the edit is left out.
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
**Imported by:** [[engine.mqt.case_store]], [[engine.mqt.runner]], [[engine.mqt.suite]], [[engine.registry]], [[gui.app]], [[gui.mqt_checklist]], [[gui.mqt_panel]], [[gui.overlay_window]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `Test` | 46 |  |
| class | `OperatingPoint` | 67 |  |
| class | `Plan` | 79 |  |
| def | `profile_path` | 89 |  |
| def | `_text` | 93 |  |
| def | `_header` | 101 | (index, [(column index, name)]) of the header: the first row with a value; Note columns left out. |
| def | `read_profile` | 110 | (columns, rows) of a profile workbook as it is: the first sheet's header and rows (Note columns left out), |
| def | `_cell` | 142 |  |
| def | `write_profile` | 152 | Write rows into the workbook's profile columns (its header and Note columns as they are), clearing the rows |
| def | `_rows` | 177 |  |
| def | `set_edits` | 181 | The MQT Profiles window's edits (`{"<REGION>/<file>`": {"columns", "rows", "base"}}) that builtin() lays over |
| def | `edit_of` | 189 | The edit of this workbook ("`<REGION>/<file>`") that still holds: the workbook's header and rows are as they |
| def | `_edited` | 202 |  |
| def | `_natural` | 207 |  |
| def | `workbooks` | 211 | The region's profile workbooks ("`<REGION>/<file>`"), in natural order (5.1.9 before 5.1.10); Excel's ~$ lock |
| def | `roles` | 225 | What each workbook column holds: time, voltage, frequency, rf, xf, scr, pref, angle (None: not known). |
| def | `_varies` | 230 |  |
| def | `_auto_test` | 238 | A test for a workbook no plan test names: id / number / name from its file name, kind from its columns. |
| def | `rows_of` | 267 | The test's profile rows: its own, else its workbook's. |
| def | `columns_of` | 272 | The rows' columns: the test's own, else its workbook's (None: rows in the pre-2026-11-05 format). |
| def | `_test` | 282 |  |
| def | `_ops` | 293 |  |
| def | `builtin` | 297 | The region's built-in plan: `plans\<region>.json's` tests whose workbook is there (or that need none) and a test |
| def | `tests` | 323 | The region's built-in tests, in order ([] when it has none). |
| def | `find` | 328 |  |
| def | `key_of` | 332 | A run's edited-rows key of a test. |
| def | `resolve` | 337 | The region's tests with a run's edited rows ({key: rows}) laid over the built-in ones. |
| def | `load` | 346 | A run's plan: its own (v["plan"], as a run's plan.json) or the region's built-in one with its edited profiles, |
| def | `from_values` | 366 | A run's tests (load(v).tests). |
| def | `storage` | 374 | The run's plant charges: its Resource type is a storage one (settings.MQT_STORAGE; engineer 2026-11-11). A |
| def | `applies` | 383 | (True, "") when the test is for this plant, else (False, why). MISO BPM-015 r32 I-5.1.1 note 48: Pmin |
| def | `to_dict` | 394 | The plan as plain data, every profile's rows and columns written out (a run's plan.json). |
| def | `_number` | 405 |  |
| def | `resolve_op` | 412 | The operating point's targets: {"P0" MW, "q_target" None / "lag" / "lead", "Q0" MVAr, "V0" p.u., "scr"}. |
| def | `case_folder` | 431 | An operating point's case step in a run: `<run>\00_case_<op` id>. |
| def | `ops_used` | 436 | Ids of the operating points the given tests run on, in test order (tests not built yet left out). |
<!-- auto:end -->

## In context

[[mqt-plans-and-operating-points]] and [[mqt-profile-workbooks]]: plans as data, no psspy.
