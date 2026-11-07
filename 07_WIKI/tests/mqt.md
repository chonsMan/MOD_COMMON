---
type: test
sources:
  - MOD_PSSE/04_GUI_V1/engine/mqt/runner.py
  - MOD_PSSE/06_MARKDOWN/MQT_V2_Plan.md
  - MOD_PSSE/06_MARKDOWN/completed/MQT_Tests_Plan.md
updated: 2026-11-06
tags: [test, mqt]
---
# MQT: Model Quality Tests (category MQT)

The IBR Test Tool's region tests rebuilt on this app's pipeline, PRC-style: one subfolder per step, each its own
worker ([[engine.mqt.runner]]).

**Run folder:** `config.json`, `meta.json`, `log.txt`, `mqt_summary.json`, `plan.json`; `00_case` (the loaded SAV read, with **Use
loaded SAV**, the default since 2026-11-06) or `00_case_<op id>` per operating point used (off: [[mqt-kept-cases]]); `NN_<test id>` per test (NN = its place in the plan).

**Form:** region, test checklist ([[gui.mqt_checklist]]: number, name, operating point, length; unbuilt greyed),
Plant Pmax / Pmin, SCR: MFO / X/R, **Use loaded SAV** (every test on the SAV as it is; the line above the list
describes the case and a test whose expected case differs is marked `≠ SCR, Q`, [[engine.mqt.match]]; **Matching**
ticks the tests it fits), Rebuild cases (old way only), fault bus (Advanced). Fields show only when a ticked test needs
them ([[registry-driven-tests]]).

**Kinds** ([[engine.mqt.suite]]): `flat`; `fault` (3-phase) and `fault1ph` (true L-G via `dist_scmu_fault_3`, needs
sequence data; Training L07); `playback` (V or f at the grid, [[plbvf1-playback]]; every GENCLS but the slack's
out, relays kept: some tests are meant to trip); `pref` (Plant_ref = VAR 4 at each profile time); `scr` (ZSORCE at
each profile time, [[scr-and-zsorce]]); `paj` not built.

**Regions built:** PJM (9 tests), SRP (18), MISO (20, with operating points). Tests and points:
[[mqt-plans-and-operating-points]]; profiles: [[mqt-profile-workbooks]]; MISO vs its standard: [[miso-bpm-015]].

**Results:** MQT tab ([[gui.mqt_panel]], [[gui.step_panel]]); figures [[engine.mqt.plots]]; [[trip-detection]].

**Status (2026-11-06, branch `mqt-tests`, not on master):** v2 steps 1-2 and §12 done; next: plan editor (step 3),
PSCAD / TSAT overlays (step 4), SCR test with faults (step 5). Open: Qmax / Qmin definition, SCR for MISO SVD /
HVRT / LVRT ([[decisions]]). Check with [[check-mqt]].
