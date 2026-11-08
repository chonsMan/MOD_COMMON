---
type: module
module: engine.mqt.case_store
area: app
source: MOD_PSSE\04_GUI_V1\engine\mqt\case_store.py
source_sha: 5335b4a71512
updated: 2026-11-07
tags: [module, app]
---
# engine.mqt.case_store

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\mqt\case_store.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/mqt/case_store.py)  ·  231 lines  ·  v1

> **Purpose:** The solved cases MQT tests run on (one per operating point P / Q at the test's SCR) and which of them are
> already in `01_MODELS\_se_cases` (engineer, 2026-11-07; MQT v2 plan section 13)
>
> **Notes:** PSS(R)E-free: the MQT checklist (each row's SCR and case), the app (Run / Build Cases), the case window
> and the runner (engine/mqt/runner.py: run, build) use it. Only for a plan that uses SCRs (MISO); other
> regions run every test on the loaded SAV as it is.
> A test's case: P from the MFO (Pmax = MFO; Pmin = -MFO for a BESS, Plant Pmin &lt; 0, else 0; "`<n>%`" of the
> MFO), Q = 0 / Qmax / Qmin (default +/-Q_SHARE of the MFO, Qmin 0 unless BESS; editable in the Build Cases
> window), V the point's (p.u. at the POM), and the SCR on its checklist row (v["test_scrs"]), which defaults
> to the BPM's: the point's SCR (MISO: 3), the SCR test's first (20), DEFAULT_SCR where the BPM says N/A.
> Found = a State Estimation summary (`<case>.json`, engine/se_cases.write_summary) made from the loaded SAV with
> the same P0 / Q0 / V0, SCR, MFO and X/R (a different MFO or X/R is another case, engineer 2026-11-07), whose
> SE converged. Missing cases are made by Build Cases (runner.build: State Estimation + SCR + flat run, one SE
> per P / Q for all its SCRs), saved as `<SAV>_<P>_<Q>[_n]_SCR<n>.sav`: never over an existing file. Run is
> blocked while a ticked test's case is missing (engineer, 2026-11-07).

**Imports:** [[engine.mqt.plan]], [[engine.mqt.suite]], [[engine.se_cases]], [[settings]]
**Imported by:** [[engine.mqt.runner]], [[gui.app]], [[gui.mqt_case_window]], [[gui.mqt_checklist]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `uses_cases` | 33 | The plan runs its tests on their own cases (it has operating points with an SCR: MISO). |
| def | `q_defaults` | 38 | (Qmax, Qmin) MVAr: +/- Q_SHARE of the MFO; Qmin 0 for a plant that doesn't charge. |
| def | `case_inputs` | 44 | {"mfo", "xr", "qmax", "qmin", "bess"} from a run's values (blank Qmax / Qmin = the defaults). |
| def | `default_scr` | 55 | The BPM's SCR for a test: the SCR test's first, else its point's, else DEFAULT_SCR (N/A). |
| def | `test_scr` | 66 | The SCR of a test's case: its row's (scrs = v["test_scrs"], {test id: SCR}), else the BPM's. |
| def | `_p` | 72 |  |
| def | `_q` | 83 |  |
| def | `_stem` | 88 |  |
| def | `point_of` | 93 | (P0, Q0, V0) of an operating point for these case inputs. |
| def | `needed` | 99 | {test id: case} for the tests on an operating point; tests sharing a case share one dict |
| def | `runnable` | 116 | The test would run (built, its workbook plays, for this plant). |
| def | `_norm` | 127 |  |
| def | `_near` | 131 |  |
| def | `summaries` | 138 | The usable State Estimation summaries in folder (default _se_cases) made from source with this MFO and X/R: |
| def | `_at` | 158 |  |
| def | `find` | 163 | The SAV of a summary made from source for this case, or None. |
| def | `lineup` | 172 | The checklist's rows: {test id: {"scrs": SCRs with a case for its P / Q, sorted; "sav": its case at the row's |
| def | `_tests` | 197 | The run's ticked tests that would run on an operating point. |
| def | `missing` | 204 | (case_inputs, {test id: case}, [cases not in _se_cases]) for a run's ticked tests and the loaded SAV (a path), |
| def | `sav_out` | 223 | `_se_cases\<SAV>_<stem>[_n].sav` whose `<..>_SCR<n>.sav` cases (se_cases.case_path) don't exist yet. |
<!-- auto:end -->

## In context

MQT v2 plan §13 (engineer, 2026-11-07): which solved case each MISO test runs on (its operating point's P / Q from
the MFO, at the SCR on its checklist row, default the BPM's via `default_scr`) and whether `_se_cases` has it, by the
State Estimation summaries that [[engine.se_cases]] writes (`summaries`; hand-made cases from the
[[state-estimation-test]] count). PSS(R)E-free: [[gui.mqt_checklist]] `lineup` (each row's SCR list and case),
[[gui.app]] (Run blocked on `missing`; Build Cases) and [[engine.mqt.runner]] (`build`, `run`). A different MFO or X/R
is a different case; `sav_out` never overwrites a file. SCR rule: [[scr-and-zsorce]]; Q share: [[miso-bpm-015]]. Test
page: [[mqt]].
