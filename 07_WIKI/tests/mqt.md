---
type: test
sources:
  - MOD_PSSE/04_GUI_V1/engine/mqt/runner.py
  - MOD_PSSE/06_MARKDOWN/MQT_V2_Plan.md
  - MOD_PSSE/06_MARKDOWN/completed/MQT_Tests_Plan.md
updated: 2026-12-04
tags: [test, mqt]
---
# MQT: Model Quality Tests (category MQT)

The IBR Test Tool's region tests rebuilt on this app's pipeline, PRC-style: one subfolder per step, each its own
worker ([[engine.mqt.runner]]).

**Run folder:** `config.json`, `meta.json`, `log.txt`, `mqt_summary.json`, `plan.json`; `00_case` (the loaded SAV read; runs
before 2026-11-06 have `00_case_<op id>` instead, [[mqt-kept-cases]]); `NN_<test id>` per test (NN = its place in the plan).

**Form:** region, test checklist ([[gui.mqt_checklist]]: number, name, operating point, length; unbuilt greyed),
Plant Pmax / Pmin, SCR: MFO / X/R (the line above the list
describes the loaded SAV, no warnings, [[engine.mqt.match]]; MISO **SCR 3** / **SCR 20** / **SCR X** buttons tick a
group's tests by the BPM's SCR), fault bus (Advanced). MISO: each test runs on its own case (P / Q from the MFO) at the
SCR on its row (BASE = the loaded SAV, X = SCR X, or a number; default the BPM's: 3, 20, X where N/A); each row shows
its case in `_se_cases` or "no case". **Build Cases** (its own run, `mqt_cases`) holds MISO's plant values (MFO, X/R,
SCR X, BESS / PV, Qmax, Qmin: not on the MISO form) and makes the ticked tests' missing cases, or all with Overwrite;
Run is blocked until they exist ([[engine.mqt.case_store]], [[gui.mqt_case_window]]). Fields show only when a ticked test needs
them ([[registry-driven-tests]]).

**Kinds** ([[engine.mqt.suite]]): `flat`; `fault` (3-phase) and `fault1ph` (true L-G via `dist_scmu_fault_3`, needs
sequence data; Training L07); `playback` (V or f at the grid, [[plbvf1-playback]]; every GENCLS but the slack's
out, relays kept: some tests are meant to trip); `pref` (Plant_ref = VAR 4 at each profile time); `scr` (ZSORCE at
each profile time, [[scr-and-zsorce]]; MISO's with a bolted fault at the POM before each change, the plan test's
`fault_cycles`, since 2026-12-04); `paj` not built.

**Regions built:** PJM (9 tests), SRP (18), MISO (20, with operating points), ERCOT (24, since 2026-11-11; no
operating points yet). Tests and points:
[[mqt-plans-and-operating-points]]; profiles: [[mqt-profile-workbooks]]; MISO vs its standard: [[miso-bpm-015]].

**Results:** MQT tab ([[gui.mqt_panel]], [[gui.step_panel]]); figures [[engine.mqt.plots]]; [[trip-detection]].
Plots (2026-12-03, engineer): panels V, Q, P, f for every test, titles Voltage [p.u.] / Q [MVAr] / P [MW] /
Freq. [Hz] lined up ([[mod_runner.plotting.plots]] `fixed_ylabel`), frequency blue; PSCAD black dashed and TSAT
brown dotted ([[mod_runner.overlays]], files and offsets in [[gui.overlay_window]], no per-file start); one **Start**
on the form (`plot_start`) cuts every trace; with an overlay the axes take every trace; the SCR test's SCR dashed
orange on a right-hand axis; faults shaded. **⧉ Pop out** for the Plots panel and the Tests list
([[mod_runner.gui.popout]]), **Legend** tick on the Plots bar ([[mod_runner.gui.plot_panel]]).

**Status (2026-12-04, `master`; work goes on in `mqt-updates`):** v2 steps 1, 2, 4 (overlays, POI), 5 (SCR faults)
and the docs of 6 done; step 3 (plan editor) left out for now (engineer). Open: SCR for MISO SVD / HVRT / LVRT, the
packaged-build check ([[decisions]]). Check with [[check-mqt]]. Tuning REEC against these results: Training L10
([[source-training-guide]]).

Standalone (no GUI) versions of these tests: [[standalone-v2-scripts]].
