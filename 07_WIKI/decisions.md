---
type: hub
sources:
  - MOD_PSSE/06_MARKDOWN/*
  - MOD_PSSE/CLAUDE.md
  - memory notes
updated: 2026-11-06
tags: [hub, decisions]
---
# Decisions

Newest first. Who / when / why, and the page it shapes. Open items at the top.

## Open (the engineer's call)

- **Nominal vs first-row hold** in MQT playback; workbook fixes (SRP 11_2, 18_2, MISO 5.1.4b 59.7 Hz). [[mqt-profile-workbooks]]

## Made

- 2026-11-06, engineer: MISO SVD / HVRT / LVRT default to SCR 3 (BPM-015), not 1000; the engineer may still run them on an SCR 1000 case (warning only). HFRT / LFRT / PVTs stay SCR 1000. Plan §13 item 12, not built yet. [[miso-bpm-015]]
- 2026-11-06, engineer: MQT Qmax / Qmin read at the POC = MPT HV side (BPM-015 Order 827 text); 32.87 % of Pmax in MW (warning only, the engineer types Q); the SE takes a list of SCRs, X/R default 5. State-estimated cases (every category) go to `02_WRK_DIR\01_MODELS\_se_cases`, the client's SAV stays in `01_MODELS`; the workspace holds one plant and moves to `01_CLIENTS` when done. Plan §13. [[state-estimation-test]] [[workspace-and-folders]]
- 2026-11-06, engineer: no automatic MQT cases. The engineer builds each case with the State Estimation test (new optional SCR / X/R / MFO, a 10 s flat run, a summary); the MQT run uses the loaded SAV as it is, reads its SCR and POM P / Q and warns per test whose expected case differs; one SAV per run. Replaces the kept cases (§12) and v2 decision 12 (inverter limits). Plan §13, not built yet. [[mqt-kept-cases]]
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
