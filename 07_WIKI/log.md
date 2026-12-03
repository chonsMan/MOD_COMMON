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

## [2026-11-06] ingest | MQT v2 §13 step (d): automatic cases removed
engine.mqt.cases deleted (module page removed); mqt-kept-cases is now a history page. Updated mqt, gui.mqt_panel,
engine.mqt.runner, registry-driven-tests, two-process-architecture, decisions, index.

## [2026-11-06] ingest | BESS-only MQT tests
plan.Test.plant / applies; MISO 5.1.1-3 / -4 BESS only (Plant Pmin < 0). Updated miso-bpm-015,
mqt-plans-and-operating-points, decisions; module pages synced.

## [2026-11-07] ingest | MQT: warnings removed, SCR only where the BPM sets SCR 3
MISO points pmax_q0 / p50_q0 / p50_q0_nh (no SCR); checklist / runner / tab warnings gone. Updated miso-bpm-015, mqt,
mqt-plans-and-operating-points, engine.mqt.match, gui.mqt_panel, decisions.

## [2026-11-07] ingest | MQT: run-time SCR, SCR 3 / Other / SCR 20 buttons
Updated mqt, engine.mqt.match, scr-and-zsorce, decisions; module pages synced.

## [2026-11-07] ingest | MQT: buttons SCR 3 | SCR 20 | SCR X
"Other" button and "Other tests' SCR" field renamed SCR X. Updated mqt, gui.mqt_checklist, scr-and-zsorce, decisions.

## [2026-11-07] ingest | MQT: group buttons tick the whole group
Fit check removed (match.differences / expected_q). Updated mqt, engine.mqt.match, gui.mqt_checklist, decisions.

## [2026-11-07] ingest | MQT: each test on its own case, built when missing
New engine.mqt.case_store, gui.mqt_case_window; runner builds 00_se steps; run-time case_scr removed. Updated mqt,
scr-and-zsorce, decisions, module pages synced.

## [2026-11-07] ingest | MQT: Build Cases apart from runs, SCR per test row
mqt_cases run (runner.build); checklist rows SCR + case; SCR X field removed; Run blocked on missing cases. Updated mqt,
scr-and-zsorce, decisions, module pages.

## [2026-11-08] ingest | MQT: plant values in Build Cases, BASE / X rows, Overwrite
Updated mqt, decisions, module pages.

## [2026-11-11] ingest | MQT: profiles folder in MOD_PSSE, per-user edits + Overwrite Excel, ERCOT plan
settings / make_dist read MOD_PSSE\MQT_PROFILES; plan.set_edits / edit_of; profile_editor on_overwrite; plans\ERCOT.json
(24 tests). Updated mqt-profile-workbooks, mqt-plans-and-operating-points, mqt, workspace-and-folders, packaging,
decisions, index, module pages.

## [2026-11-21] ingest | V2_SCRIPTS: standalone MQT and PRC-029-1 scripts
MOD_PSSE 9db13f3. New workflow standalone-v2-scripts; linked from mqt, prc-029-1, workspace-and-folders, index;
decision added. Modules not synced (V2_SCRIPTS is not a sync source; the scripts are not modules).

## [2026-11-21] ingest | MOD_PSLF V3_SCRIPTS, plots_v2 played-trace fix
MOD_PSLF b32cac1 (standalone PSLF MQT / PRC scripts), MOD_PSSE 29f0b50. standalone-v2-scripts gains a PSLF section;
index and decisions updated.

## [2026-12-02] ingest | Report tab ported to PSS®E (shared mod_runner.report)
New test page report-tab and source-report-tab-plan; module pages for mod_runner.report (tables, steady_state, plots)
and gui.report_panel; decision added; index updated. Also caught up on modules nobody had ingested (compare_bar,
icons, overlays, plotting.compare, gui.overlay_window, engine.plot_bus: one-line contexts from their headers) and
dropped gui.bus_panel (deleted in the MOD_PSSE working tree; pom-branch and state-estimation-test say so).

## [2026-12-04] ingest | MQT 2026-12-03 plot / form rework, v2 step 5 (SCR faults), L10
MOD_PSSE 7dbd963, aa125e2 (master, mqt-updates). Updated mqt, scr-and-zsorce, source-mqt-v2-plan,
source-training-guide, decisions; new module page mod_runner.gui.popout (indexed); module pages synced (21).
Step 3 (plan editor) left out for now (engineer).
