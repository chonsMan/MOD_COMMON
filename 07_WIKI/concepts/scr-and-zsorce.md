---
type: concept
sources:
  - MOD_PSSE/04_GUI_V1/engine/mqt/suite.py (header)
  - MOD_PSSE/CLAUDE.md (Verified facts)
  - MOD_PSSE/06_MARKDOWN/MQT_V2_Plan.md §12
updated: 2026-12-04
tags: [concept, mqt, psse]
---
# SCR and the slack's ZSORCE

The grid is the slack machine: a Thevenin source (PLBVF1 holding V0, [[plbvf1-playback]]) behind its ZSORCE. Grid
strength = ZSORCE.

**MQT SCR rule** (PJM DMDG §10.4; [[engine.mqt.suite]] `scr_impedance` / `set_scr`):
`ZSORCE = MBASE / (MFO x SCR)` on the slack's own MBASE, at the form's X/R (default 5), so the short-circuit MVA at
the slack bus is SCR x MFO. MFO = the form's **SCR: MFO**, blank = Plant Pmax.

- MQT (2026-11-07): each MISO test runs on its own case saved at its SCR ([[engine.mqt.case_store]]: the SCR on its
  checklist row, default the BPM's: 3, the SCR test's first 20, 1000 where N/A), from `_se_cases`, made by Build Cases. (A
  short-lived run-time SCR set on the loaded case matched a saved SCR case to 0.0002 MW on Robin HFRT / SVD.)
- A mid-run `machine_chng_4` of ZSORCE takes effect without `fact` (Mammoth 2026-11-03); ierr -1 = warnings only.
  That is how the MQT SCR test steps SCR at each profile time ([[run-pipeline]]).
- **SCR doesn't change the load flow** (ZSORCE is dynamics only): SCR 3 and SCR 20 Pmax / Q0 solved identically on
  Robin. So an MQT run does one state estimation per P / Q / V and only sets ZSORCE per SCR ([[mqt-kept-cases]]).
- MISO's SCR test (BPM-015 r32 I-5.1.10) faults the POM before each SCR change: a bolted 3-phase fault
  `fault_cycles` long (6, the plan test's field, [[engine.mqt.plan]]), cleared as the SCR changes
  (`run_test._run_steps`, [[engine.run_test]]; MQT v2 step 5, 2026-12-04). Robin's PSCAD / TSAT do the same with 4
  cycles at 15 … 85 s, so its overlay needs a −5 s offset.
- Robin ES's own SCR 3 / 20 / 1000 SAVs follow the same rule (SCR 1000 matched to 5 digits, 2026-11-05).
- Per-SCR "ready case" fields were built and then removed at the engineer's request (2026-11-06): every SCR comes
  from MFO / X/R.
- MISO BPM-015 says SCR 3 / X/R 5 for its tests; the built-in MISO plan follows Robin's report (SCR 1000 for SVD,
  HVRT, LVRT ...): see [[miso-bpm-015]].
