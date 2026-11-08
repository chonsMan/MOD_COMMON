---
type: module
module: engine.mqt.suite
area: app
source: MOD_PSSE\04_GUI_V1\engine\mqt\suite.py
source_sha: 86ebebe44b54
updated: 2026-11-07
tags: [module, app]
---
# engine.mqt.suite

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\mqt\suite.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/mqt/suite.py)  ·  287 lines  ·  v1

> **Purpose:** MQT (Model Quality Tests): what each test kind needs (profile checks, step values) and the DYR for one test step
>
> **Notes:** Plan: `06_MARKDOWN\completed\MQT_Tests_Plan.md`. Imports no psspy (the GUI uses it; psspy is passed in to
> prepare), as `engine\prc\suite.py`. The tests themselves are plans (engine/mqt/plan.py, MQT v2 step 1).
> Profiles: the region workbooks (`settings.MQT_PROFILE_DIR\<REGION>\*.xlsx`, engineer 2026-11-05), read as
> they are (plan.read_profile); played() turns a workbook's rows into what the kind plays:
> flat              t_stop
> fault, fault1ph   t_fault, t_clear, t_stop, r_ohm, x_ohm (0 / 0 = bolted)
> playback          time, voltage, frequency: PLB breakpoints as PRC's, V0 = the slack's source voltage
> pref              time, pref_mw          paj  time, angle_deg          scr  time, scr
> Simulation rules (plan section 1): playback steps comment out every GENCLS but the slack's (write_playback_dyr
> replaces that one with PLBVF1) and keep every relay (some tests are meant to trip); flat, fault and Pref steps
> run on the DYR as it is, as the IBR tool's do; every step at PRC's DELT and sample cap.
> fault1ph is a real line-to-ground fault (dist_scmu_fault_3, from the case's sequence data), not the IBR tool's
> dist_bus_fault_3, which applies its admittance as a balanced shunt: a bolted 3-phase fault (plan section 6.6).
> Pref: Plant_ref = MW / plant controller MVA base at each row's time, as the IBR tool (plan section 6.3).
> SCR (plan section 6.5, PJM DMDG section 10.4): the slack is the grid's Thevenin source, PLBVF1 holding V0
> behind its ZSORCE; at each row's time ZSORCE = MBASE / (MFO x SCR) on the slack's own base, at the form's
> X/R, so the short-circuit MVA at the slack bus is SCR x MFO (MFO typed on the form).
> Test order and folder numbers follow the region's plan (`plans\<region>.json`, from the IBR tool's REGION_TESTS).
> MQT Profiles window (mod_runner/gui/profile_editor.py): every workbook whose test kind is in EDITABLE, as
> it is; Save writes the workbook (plan.write_profile). A run's own edited rows (v["profiles"]) still apply.
> A step's config.json carries its whole test (mqt_kind, mqt_signal, mqt_number, mqt_name, mqt_profile, and
> profile_rows / profile_columns for the kinds in ROWS_IN_CONFIG; flat / fault as their step values), so it
> re-runs without the plan; a step config from before MQT v2 (no mqt_kind) is looked up in the region's
> built-in plan.

**Imports:** [[engine.mqt.plan]], [[engine.playback]], [[engine.prc.suite]], [[engine.psse_session]]
**Imported by:** [[engine.mqt.case_store]], [[engine.mqt.plan]], [[engine.mqt.runner]], [[engine.run_test]], [[engine.se_cases]], [[gui.app]], [[gui.mqt_checklist]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `check_profile` | 48 | Raise ValueError unless rows fit the test kind's columns (see the header). |
| def | `preview` | 76 | (t, y) points of what the step plays, for the MQT Profiles window ([] = nothing to draw). |
| def | `_f` | 94 |  |
| def | `played` | 101 | The test's profile as its kind plays it, from the workbook's rows (plan.read_profile) or the given ones: |
| def | `check_test` | 171 | Raise ValueError unless the rows (else the test's workbook's) play for the test's kind. |
| def | `sim_length` | 176 | Simulated length [s] of the test (its own rows, else its workbook's). |
| def | `step_values` | 186 | Values of the test's step config from its rows (times in s; fault impedance in ohms). |
| def | `step_test` | 199 | The MQT step's test, from its config.json; one written before MQT v2 (no mqt_kind) names a built-in test. |
| def | `step_tdef` | 214 | The MQT step's TestDef for its test: a fault (run_test's bump test path, 3- or 1-phase) or a PLBVF1 |
| def | `stepped_rows` | 227 | Pref / SCR step: [(time s, value)] from the step's profile_rows (or, before MQT v2, its built-in profile). |
| def | `scr_impedance` | 234 | Slack ZSORCE (p.u. on its MBASE) for a short-circuit MVA of scr x mfo at its bus, at X/R xr (PJM DMDG 10.4: |
| def | `set_scr` | 241 | Set the slack's ZSORCE for this SCR (scr_impedance). Returns the log line. |
| def | `prepare` | 252 | Playback step: profile.csv + mqt.plb from the slack's source voltage (slack_source_v), and `<run>\<dyr>_mqt.dyr` with every GENCLS |
<!-- auto:end -->

## In context

What each MQT kind plays and the DYR for a step ([[mqt]], [[plbvf1-playback]], [[scr-and-zsorce]]).
