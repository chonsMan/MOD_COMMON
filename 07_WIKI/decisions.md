---
type: hub
sources:
  - MOD_PSSE/06_MARKDOWN/*
  - MOD_PSSE/CLAUDE.md
  - memory notes
updated: 2026-12-04
tags: [hub, decisions]
---
# Decisions

Newest first. Who / when / why, and the page it shapes. Open items at the top.

## Open (the engineer's call)

- **ERCOT operating points** (P / Q / SCR per test): to come from the engineer; until then ERCOT's tests run on the loaded SAV. [[mqt-plans-and-operating-points]]
- **Nominal vs first-row hold** in MQT playback; workbook fixes (SRP 11_2, 18_2, MISO 5.1.4b 59.7 Hz). [[mqt-profile-workbooks]]

## Made

- 2026-12-04, engineer: MQT v2 step 3 (plan editor) left out for now; step 5 built as BPM-015 I-5.1.10 (6-cycle POM fault before each SCR change); the packaged-build check comes at the end. The weak-SCR stability check for the REEC auto-tune is not adopted (SCR 1 too strict). [[mqt]]
- 2026-12-03, engineer: MQT plots: one Start on the form for every trace (no per-file start; the offset stays per file), PSCAD black / TSAT brown, axes fit every trace with an overlay, panels V, Q, P, f for every test with lined-up titles, frequency blue, the SCR test's SCR dashed orange on a right axis; form: POI on the Region row, Tests rows on two lines; Pop out (Plots, Tests) and a Legend tick in both apps. [[mqt]]
- 2026-12-02, engineer ("go with your recommendations"; REPCC is the same model): the PSLF Report tab is ported as one shared copy (`mod_runner\report\`, PSLF re-verified identical); catalogue covers every wind model, PLNTB1, HPLNTDU, REPCC; Provided / OEM columns never checked, one column per unit read in DYR order; Table 4-1 Qmax / Qmin pass on either √(Mbase² − Pmax²) or the SAV's own limits; Add plots tiebreaks Vreg / Vref and PV / BESS; tab hidden without MOD; all four buttons; relay tables later. [[report-tab]]
- 2026-11-21, engineer: the same standalone scripts for PSLF in `MOD_PSLF\V3_SCRIPTS` (V2 PSLF layout), MQT on the PSLF spike findings. [[standalone-v2-scripts]]
- 2026-11-21, engineer: standalone V2 scripts in `MOD_PSSE\V2_SCRIPTS` for every built MQT and PRC-029-1 test, written like the V1 scripts (MOD_026_Vref_v1 skeleton) on 36.6 / PSSPY314; they read the MQT workbooks read only, run the case the engineer gives (no SE in the scripts), and write to `_runs\_v2_scripts`. [[standalone-v2-scripts]]
- 2026-11-11, engineer: the MQT profile workbooks live in `MOD_PSSE\MQT_PROFILES` (moved from `MOD_COMMON`). Changing the Excel is the executive command (permanent); the MQT Profiles window's Save keeps edits per user and only Overwrite Excel writes a workbook. [[mqt-profile-workbooks]]
- 2026-11-11, engineer: ERCOT has a plan: all 24 workbooks as named tests, MISO-style cases once the engineer gives the points; no flat run or fault test for ERCOT. [[mqt-plans-and-operating-points]]
- 2026-11-08, engineer: MISO plant values (MFO, X/R, SCR X, BESS / PV, Qmax, Qmin) live only in the Build Cases window; SCR boxes offer BASE (loaded SAV), X, 3, 1000 and any SCR with a case; Build Cases can overwrite existing cases. [[engine.mqt.case_store]]
- 2026-11-07, engineer: Build Cases is its own run, apart from the tests; each MISO test row picks its case's SCR (default the BPM's, 1000 where N/A; SCR X field removed) and shows the case it lines up with; Run blocked while a ticked test's case is missing. [[engine.mqt.case_store]]
- 2026-11-07, engineer: MISO tests each run on their own case (P / Q from the MFO, Qmax / Qmin ±32.87 % of it, Qmin 0 PV; at the test's SCR) from `_se_cases`, built when missing after the MQT cases window (SCR, X/R, MFO, Qmax, Qmin); flat run each; a different MFO / X/R is another case. Replaces the run-time SCR on the loaded SAV. [[engine.mqt.case_store]]
- 2026-11-07, engineer: the SCR group buttons tick the whole group (no P / Q fit check: a case that fit none unticked everything). [[mqt]]
- 2026-11-07, engineer: MISO SCR choices SCR 3 / SCR 20 / SCR X as checklist buttons (renamed from Other, same day); each test's SCR set on the loaded case at run time (SCR X, default 1000), so one case per P / Q. [[scr-and-zsorce]]
- 2026-11-07, engineer: no expected-case warnings in MQT (one case per run, so most tests would always be marked); MISO points have an SCR only where BPM-015 sets SCR 3 (SFD, HFRT, LFRT, PVTs, SCR test: no SCR). [[mqt-plans-and-operating-points]]
- 2026-11-06, engineer: BESS-only tests are accounted for: MISO 5.1.1-3 / -4 (Pmin, BPM-015 note 48) run only when Plant Pmin < 0 (storage), else greyed / skipped. [[miso-bpm-015]]
- 2026-11-06, engineer: MISO SVD / HVRT / LVRT default to SCR 3 (BPM-015), not 1000; the engineer may still run them on an SCR 1000 case (warning only). HFRT / LFRT / PVTs stay SCR 1000. Plan §13 item 12, not built yet. [[miso-bpm-015]]
- 2026-11-06, engineer: MQT Qmax / Qmin read at the POC = MPT HV side (BPM-015 Order 827 text); 32.87 % of Pmax in MW (warning only, the engineer types Q); the SE takes a list of SCRs, X/R default 5. State-estimated cases (every category) go to `02_WRK_DIR\01_MODELS\_se_cases`, the client's SAV stays in `01_MODELS`; the workspace holds one plant and moves to `01_CLIENTS` when done. Plan §13. [[state-estimation-test]] [[workspace-and-folders]]
- 2026-11-06, engineer: no automatic MQT cases. The engineer builds each case with the State Estimation test (new optional SCR / X/R / MFO, a 10 s flat run, a summary); the MQT run uses the loaded SAV as it is, reads its SCR and POM P / Q and warns per test whose expected case differs; one SAV per run. Replaces the kept cases (§12) and v2 decision 12 (inverter limits). Plan §13, built and the automatic cases removed 2026-11-06 (step d). [[mqt-kept-cases]]
- 2026-11-06, engineer: SCR ready-case fields removed; every SCR from MFO / X/R. [[scr-and-zsorce]]
- 2026-11-05, engineer: MQT cases made once per base SAV in `_runs\_mqt_cases`, reused by default, Rebuild option; DYR never part of the match. [[mqt-kept-cases]]
- 2026-11-05, engineer: MISO plan follows Robin's report Table 3-1 (SCR 1000 for SVD, HVRT, LVRT, HFRT, LFRT, PVTs). [[miso-bpm-015]]
- 2026-11-05, engineer: the region workbooks are the MQT profiles, read as they are; Save writes them. [[mqt-profile-workbooks]]
- 2026-11-05, engineer: MQT v2: tests and operating points as plan data. [[mqt-plans-and-operating-points]]
- 2026-11-05: play-in folder split `MOD\FIELD`, `MOD\PSCAD`, `MQT\PSCAD`, `MQT\TSAT`. [[workspace-and-folders]]
- 2026-11-03, engineer: PLNTBU1 = PLNTB1 in user-model form, treated as one model. [[ppc-families]]
- 2026-10-28: PRC run length per test (`t_hvrt` .. `t_lfrt`) replaces HVRT full length. [[prc-029-1]]
- 2026-10-26: feed forward built and verified. [[feed-forward]]
- 2026-10-20: PRC lead / lag SE in WMOD 1 (QT / QB limits), was WMOD 3. [[prc-029-1]]
- 2026-10-20, engineer: IBR Test Tool is read only from MOD_PSSE work; differences documented on this side.
- 2026-10-19, engineer: LVRT lag tap guard margin Vup - 0.005 p.u. [[lvrt-lag-tap-guard]]
- 2026-10-19, engineer: SE limits opened by 5 % (`LIMIT_MARGIN`); SAV PMAX / PMIN unchanged. [[state-estimation]]
- 2026-10-19: PRC-029-1 suite design (one click, own SE, CSV profiles). [[source-prc029-plan]]
- 2026-10-14/15: SE control modes, full lead / lag, MPT tap, regulated bus. [[source-state-estimation-control-modes]]
- 2026-10-05: GUI port decisions. [[source-psse-gui-plan]]
