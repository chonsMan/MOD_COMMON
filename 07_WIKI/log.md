---
type: hub
sources:
  - this wiki
updated: 2026-11-06
tags: [hub, log]
---
# Log

Append-only. `grep "^## \[" log.md | tail -5` shows the last five entries.

## [2026-11-06] ingest | Wiki created from MOD_PSSE (branch mqt-tests, 83374e3 + uncommitted §12 work)
Built from the code headers (`04_GUI_V1`, `03_COMMON_SCRIPTS`, `MOD_COMMON\mod_runner`: 49 module pages via
`_tools/sync_modules.py`), `MOD_PSSE\CLAUDE.md`, the `06_MARKDOWN` plans and README, and BPM-015 r32 Appendix I-5.
Pages: overview, decisions, 22 concepts and tests, 5 workflows, 11 source summaries. Engineer chose scope (MOD_PSSE
only) and place (`MOD_COMMON\07_WIKI`).

## [2026-11-06] ingest | MQT v2 plan §13: hand-made cases; BPM-015 pf location
Engineer: no automatic MQT cases; State Estimation gets SCR / X/R / MFO, flat run, summary; the MQT run uses the loaded
SAV and warns per test. BPM-015 r32 read for where 0.95 pf / 32.87 % applies (I-5 silent; Order 827 text: MPT high
side; Robin Qmin = 0.3287 x 400 at the POM). Updated decisions, miso-bpm-015, mqt-kept-cases,
mqt-plans-and-operating-points, state-estimation-test, source-mqt-v2-plan.

## [2026-11-06] ingest | MQT v2 plan §13 answers
Engineer: Q at the POC = MPT HV side; 32.87 % of Pmax (MW); SE on a list of SCRs; cases in
`01_MODELS\_se_cases`, one plant per workspace. Updated decisions, miso-bpm-015, state-estimation-test,
workspace-and-folders.

## [2026-11-06] ingest | MISO SVD / HVRT / LVRT SCR settled
Engineer: SCR 3 by default (BPM), SCR 1000 allowed with a warning. Plan §13 item 12; decisions, miso-bpm-015.

## [2026-11-06] ingest | MQT v2 §13 step (a) built: State Estimation SCR list, flat run, summary
New module engine.se_cases (page written); registry / run_test / settings / gui changes synced. Updated
state-estimation-test. Checked on Robin ES (README, plan §13).

## [2026-11-06] ingest | MQT v2 §13 step (b) built: Use loaded SAV, case marks, MISO SCR 3
New module engine.mqt.match (page written); runner / checklist / panel / form / run_test synced. Updated mqt,
miso-bpm-015, mqt-kept-cases. Checked on Robin ES (plan §13).

## [2026-11-06] ingest | MQT v2 §13 step (c): every MISO test on hand-made Robin cases
9 cases (State Estimation + SCR list) in `01_MODELS\_se_cases`, 19 tests ok, no case mismatch; LVRT SCR 3 trips at
52.6 s (for the engineer). Plan §13; source-mqt-v2-plan unchanged (summary still true).
