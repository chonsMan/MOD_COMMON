---
type: concept
sources:
  - MOD_PSSE/04_GUI_V1/engine/mqt/plan.py
  - MOD_PSSE/04_GUI_V1/engine/mqt/plans/*.json
  - MOD_PSSE/06_MARKDOWN/MQT_V2_Plan.md §3-4
updated: 2026-11-11
tags: [concept, mqt]
---
# MQT plans and operating points

MQT v2: a region's tests are **data**, `engine\mqt\plans\<REGION>.json`, read by [[engine.mqt.plan]] (no psspy, so
the GUI reads it too).

- **Test:** id, number (e.g. `5.1.3-1`), name, kind (`flat`, `fault`, `fault1ph`, `playback`, `pref`, `scr`,
  `paj`), signal (`v` / `f`), profile (a workbook path relative to `MQT_PROFILES`: [[mqt-profile-workbooks]]), and
  optionally `op`, the operating point it runs on. Built kinds: `suite.BUILT`; `paj` (phase angle jump) is not
  built (PSCAD only in MISO anyway).
- **Operating point:** SCR (None = the case's own grid), P (`Pmax`, `Pmin`, `<n>%` of Pmax, or MW), Q (`Q0`,
  `Qmax`, `Qmin` = units at their inverter limits, or MVAr), V (p.u. at the POM), DYR ("" = the run's), and
  `needs_dyr` (e.g. no headroom: then a DYR must be given). `resolve_op` turns the words into numbers with the
  form's Plant Pmax / Pmin.
- A test with an op runs on that op's case (an `mqt_case` step, `00_case_<op id>`: [[mqt-kept-cases]]); one without
  runs on the SAV as it is.
- A run's plan is written to `plan.json`; it can be given back (`v["plan"]`). Edited rows (`v["profiles"]`) and
  op changes (`v["operating_points"]`) lay over the built-in plan.
- Each step's `config.json` carries its whole test (`mqt_kind`, `profile_rows` ...) so it re-runs without the plan.

Built-in regions with tests: PJM, SRP, MISO, ERCOT (form choices also list CAISO, ISO-NE, NYISO, SPP). ERCOT
(2026-11-11): `plans\ERCOT.json`, 24 tests, one per workbook (voltage / frequency steps, 245 / IEEE 2800 and legacy
HVRT / LVRT, GFM (AGS ESR), optional, PMVIEW, PRC-024; 3 phase angle jump tests not built; no flat run or fault); no
operating points yet (the engineer's to give), so its tests run on the loaded SAV. MISO's
points and SCRs: [[miso-bpm-015]]. Qmax / Qmin as inverter limits is MQT v2 decision 12; BPM-015 defines them as
32.87 % of rating instead. A test can be for one kind of plant: `"plant": "bess"` ([[engine.mqt.plan]] `applies`: Plant Pmin < 0;
MISO 5.1.1-3 / -4, BPM-015 note 48), greyed in [[gui.mqt_checklist]] and skipped in a run otherwise. From 2026-11-06 (plan §13) operating points are the **expected** case only: the engineer
builds the cases; the run doesn't check the SAV against them (no warnings, 2026-11-07). MISO points carry an SCR only where
BPM-015 sets SCR 3 ([[decisions]]).
