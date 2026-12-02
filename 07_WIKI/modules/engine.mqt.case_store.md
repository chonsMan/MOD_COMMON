---
type: module
module: engine.mqt.case_store
area: app
source: MOD_PSSE\04_GUI_V1\engine\mqt\case_store.py
source_sha: e2d5a9e3b825
updated: 2026-12-02
tags: [module, app]
---
# engine.mqt.case_store

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\mqt\case_store.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/mqt/case_store.py)  ·  271 lines  ·  v1

> **Purpose:** The solved cases MQT tests run on (one per operating point P / Q at the test's SCR) and which of them are
> already in `01_MODELS\_se_cases` (engineer, 2026-11-07; MQT v2 plan section 13)
>
> **Notes:** PSS(R)E-free: the MQT checklist (each row's SCR and case), the app (Run / Build Cases), the case window
> and the runner (engine/mqt/runner.py: run, build) use it. Only for a plan that uses SCRs (MISO); other
> regions run every test on the loaded SAV as it is.
> A test's case: P from the MFO (Pmax = MFO; Pmin = -MFO for a BESS, Plant Pmin &lt; 0, else 0; "`<n>%`" of the
> MFO), Q = 0 / Qmax / Qmin (default +/-Q_SHARE of the MFO, Qmin 0 unless BESS; editable in the Build Cases
> window), V the point's (p.u. at the POM), and the SCR on its checklist row (v["test_scrs"]): a number, X (the
> window's SCR X, v["scr_x"], default DEFAULT_SCR) or BASE (the loaded SAV as it is: no case). Rows default
> to the BPM's (default_row): the point's SCR (MISO: 3), the SCR test's first (20), X where the BPM says N/A
> (engineer, 2026-11-08).
> Found = a State Estimation summary (`<case>.json`, engine/se_cases.write_summary) made from the loaded SAV with
> the same P0 / Q0 / V0, SCR, MFO and X/R (a different MFO or X/R is another case, engineer 2026-11-07), whose
> SE converged. Missing cases are made by Build Cases (runner.build: State Estimation + SCR + flat run, one SE
> per P / Q for all its SCRs), saved as `<SAV>_<P>_<Q>[_n]_SCR<n>.sav`: never over an existing file, unless
> the window's Overwrite is ticked (rebuild: the found ones are made again in place, engineer 2026-11-08).
> Run is blocked while a ticked test's case is missing (engineer, 2026-11-07).

**Imports:** [[engine.mqt.plan]], [[engine.mqt.suite]], [[engine.se_cases]], [[settings]]
**Imported by:** [[engine.mqt.runner]], [[gui.app]], [[gui.mqt_case_window]], [[gui.mqt_checklist]], [[gui.test_form]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `uses_cases` | 38 | The plan runs its tests on their own cases (it has operating points with an SCR: MISO). |
| def | `q_defaults` | 43 | (Qmax, Qmin) MVAr: +/- Q_SHARE of the MFO; Qmin 0 for a plant that doesn't charge. |
| def | `case_inputs` | 49 | {"mfo", "xr", "scr_at", "scr_x", "qmax", "qmin", "bess"} from a run's values (blank Qmax / Qmin = the defaults). |
| def | `default_scr` | 60 | The BPM's SCR for a test: the SCR test's first, else its point's, else DEFAULT_SCR (N/A). |
| def | `default_row` | 71 | A row's SCR box as the BPM has it: "20" (the SCR test's first), "3" (the point's), else X (N/A). |
| def | `row_word` | 78 | A row SCR as typed: BASE, X, or a number more than 0 (ValueError otherwise). |
| def | `test_scr` | 89 | The SCR of a test's case, or None for BASE (the loaded SAV): its row's (scrs = v["test_scrs"]), else the |
| def | `_p` | 97 |  |
| def | `_q` | 108 |  |
| def | `_stem` | 113 |  |
| def | `point_of` | 118 | (P0, Q0, V0) of an operating point for these case inputs. |
| def | `needed` | 124 | {test id: case} for the tests on an operating point; tests sharing a case share one dict |
| def | `runnable` | 143 | The test would run (built, its workbook plays, for this plant). |
| def | `_norm` | 154 |  |
| def | `_near` | 158 |  |
| def | `summaries` | 165 | The usable State Estimation summaries in folder (default _se_cases) made from source with this MFO and X/R, the |
| def | `_at` | 187 |  |
| def | `find` | 192 | The SAV of a summary made from source for this case, or None. |
| def | `lineup` | 201 | The checklist's rows: {test id: {"scrs": the SCR box's list, sorted: BOX_SCRS, the test's own BPM SCR (the SCR |
| def | `_tests` | 228 | The run's ticked tests that would run on an operating point. |
| def | `missing` | 235 | (case_inputs, {test id: case}, [cases to build]) for a run's ticked tests and the loaded SAV (a path), or |
| def | `sav_out` | 263 | `_se_cases\<SAV>_<stem>[_n].sav` whose `<..>_SCR<n>.sav` cases (se_cases.case_path) don't exist yet. |
<!-- auto:end -->

## In context

MQT v2 plan §13 (engineer, 2026-11-07): which solved case each MISO test runs on (its operating point's P / Q from
the MFO, at the SCR on its checklist row, default the BPM's via `default_scr`) and whether `_se_cases` has it, by the
State Estimation summaries that [[engine.se_cases]] writes (`summaries`; hand-made cases from the
[[state-estimation-test]] count). PSS(R)E-free: [[gui.mqt_checklist]] `lineup` (each row's SCR list and case),
[[gui.app]] (Run blocked on `missing`; Build Cases) and [[engine.mqt.runner]] (`build`, `run`). A different MFO or X/R
is a different case; `sav_out` never overwrites a file. SCR rule: [[scr-and-zsorce]]; Q share: [[miso-bpm-015]]. Test
page: [[mqt]].
