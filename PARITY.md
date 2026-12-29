# Parity ledger: PSLF and PSS®E Test Runners

Started 2026-10-27. This is the one place to see what each app has. When a feature is added to one app, add or update
its row here in the same change. Background and the history of the move: `MOD_PSLF\markdowns\PSLF_PSSE_GUI_Parity_Plan.md`.

- PSLF = `MOD_PSLF\04_GUI_V3`, PSS®E = `MOD_PSSE\04_GUI_V1`, shared = `MOD_COMMON\mod_runner` (both apps import it).
- **Status values:** `shared` (one copy, here), `yes` (the app has its own copy), `no`, `n/a` (not needed for that
  simulator), `on purpose` (they differ deliberately; the note says how).

## Shared code (one copy, in `mod_runner`)

| Module | What it does | Since |
|---|---|---|
| `plotting/plots.py` | every run plot | 2026-10-07 |
| `play_in.py` | play-in CSV load, checks, name parsing | 2026-10-07 |
| `playback.py` | Vreg / Freg profiles | 2026-10 |
| `network.py` | tie-line route between the POC and the slack | 2026-10 |
| `gui/runs_panel.py`, `gui/plot_panel.py` | Runs and Plot tabs | 2026-10-07 |
| `plotting/compare.py`, `gui/compare_bar.py` | Compare: a pinned reference run drawn dotted over every figure shown (model lines carry gid = their results column; screen only) | 2026-12-02 |
| `calculator.py`, `gui/calculator.py` | Calculator; PSLF passes its own MVA-base equations (`mva_equations`), PSS®E uses the defaults | 2026-10-27 |
| `gui/proc_guard.py` | workers die with the GUI (Job Object) | 2026-10-27 |
| `prc/report.py` | PRC-029-1 Evidence Summary fill; uses the app's own `engine.prc.plots` / `engine.prc.suite` | 2026-10-27 |
| `report/tables.py`, `report/steady_state.py`, `report/plots.py`, `gui/report_panel.py` | MOD tab (was Report): model parameter tables, Tables 4-1..4-3, Add plots, and the tab itself. Each app's `07_REPORT_TABLES` passes its model-file reader (DYD / DYR), SAV reader (PSLF / psspy) and catalogue | 2026-12-02 |
| `gui/popout.py` | ⧉ Pop out / Dock: a panel in a window of its own (both apps' Plots panel; the PSS®E MQT Tests list) | 2026-12-03 |
| `gui/profile_editor.py` | PRC Profiles window; the app passes its profiles, check, preview and help (`engine.prc.suite`). Since 2026-11-03 also an optional title, columns per profile, groups (a Region choice) and a check / preview per profile, used by the PSS®E MQT Profiles window (y labels for Pref and SCR too); the defaults are the PRC window's. Since 2026-11-05 also `texts` (state / reset wording; `save_is_builtin` when Save writes the source, as the MQT window writes the region workbooks), an `on_save` that may refuse (ValueError) and `dirty()` | 2026-11-03 |

Shared modules import the running app's `settings`, `gui.theme` and `engine.*`, so each app keeps those names.

## Features

| Feature | PSLF | PSS®E | Notes / simulator facts |
|---|---|---|---|
| Flat Run, Vref / Vreg / Fref / Freg Step | yes | yes | Fref: PSLF writes `2 − f_ref/f_base`; PSS®E sets `1 − f_ref/f_base`. |
| Plant controllers stepped | repc_a/b/c/d/e | REPCA1, REPCAU1, REPCTA1, REPCC, PLNTB1 / PLNTBU1, HPLNTDU | PSLF repc_c since 2026-11-02 (tested on a repc_a case rebuilt as repc_c); PSS®E REPCC since 2026-10-20. |
| Feed forward (Vref / Fref) | yes | yes | on purpose: PSLF plays the profile offset to the solved case (`vbias` 999); PSS®E plays it absolute. |
| 3-phase fault test | yes ("3-Phase Fault") | yes ("Bump Test") | |
| Comment out frequency relays on the fault test | yes | yes | |
| State Estimation tool (control modes, measure at slack, lead / lag, MPT tap, regulated bus, POM lookup) | yes | yes | |
| SE 5 % rule asks before saving units past SAV limits | yes | no | PSS®E allows the 5 % with no warning. |
| Play-in initialization | yes | yes | |
| IC average: always the mean, and a "Cut IC window at a step" switch (`ic_step_cut`, `play_in.compute_initial_conditions(cut_at_step=)`) | yes | no | PSLF since 2026-12-16 (engineer): the IC averaging box removed, the switch in Advanced. PSS®E still has the mean / median box and always cuts. |
| Grid playback record: the slack's generator record commented out, a new one written | yes | yes | Since 2026-10-29 for PSLF. PSLF writes a new gencls (mva, h, d, ra, lppd + `plyfil`); PSS®E appends PLBVF1. The PSLF run stops on "Unable to open playback file" and when the played signal doesn't move; PSS®E has `missing_plb`. |
| Playback V0 = the source voltage behind the slack's source impedance | MQT only | yes | PSLF MQT since 2026-12-02: V0 = \|V + Z·I\| behind the written gencls ra / lppd (`engine/mqt/suite.source_v`); Vreg / PRC still start from the bus voltage. PSS®E since 2026-11-03: PLBVF1 plays the voltage behind the slack machine's ZSORCE, so V0 = \|V + ZSORCE · I\| of the solved slack (`engine/playback.slack_source_v`; Vreg, PRC, MQT). PSLF's played gencls behaves the same (engineer 2026-11-03) and still starts from the solved bus voltage, so a case with a real source impedance (gencls ra / lppd) steps at t = 0. Training L05 §8. |
| MQT voltage profile played × V0 (a workbook's 1.02 plays as V0 × 1.02, as PSCAD plays it) | no | yes | PSS®E since 2026-12-10, every region (`engine/mqt/suite.scale_v0`; engineer); before, absolute p.u. Tested on Robin with SCR at the slack generator: the slack bus overlays PSCAD's POI to 0.0002-0.0005 p.u. (`MOD_PSSE\markdowns\REEC_AutoTune_Plan.md` §8). PSLF (CAISO) still plays absolute p.u. |
| REEC auto-tune (MQT tab **Tune REEC**: REEC time constants and PI gains fitted to the MQT run's PSCAD files; grid check with a Tune anyway? override; `_REECtuned.dyr`) | no | yes | PSS®E since 2026-12-10 (`engine/reec_tune`, `MOD_PSSE\markdowns\REEC_AutoTune_Plan.md` §9; Training L10, L12). |
| MOD tuner (**Tune PPC**: the plant controller's voltage loop or frequency path fitted to finished MOD runs' field data; `_AVR_tune` / `_PFR` DYD, tuning records) | yes | no | PSLF since 2026-12-16 (`engine/mod_tune`, `gui/tune_dialog.py`, `MOD_PSLF\markdowns\MOD_AutoTune_Plan.md`): repc_a / b / d. Follows the PSS®E REEC tuner above, which fits REEC to PSCAD MQT results; records are separate per app. |
| SE non-convergence names the P0 vs PMIN..PMAX range | no | yes | PSLF says only "power flow did not solve". |
| Play-in folder split (`02_PLAY_IN\MOD\FIELD`, `MOD\PSCAD`, `MQT\PSCAD`; a folder without `MOD\FIELD` keeps its CSVs at the top) | yes | yes | PSS®E since 2026-11-05 (also `MQT\TSAT`); PSLF since 2026-12-02 (`settings.set_workspace`, no TSAT folder). |
| Several steps in one go (MOD Vreg, Freg and Fref Step: + beside the play-in, up to 4 steps run one after another) | yes | no | PSLF: Vreg since 2026-12-21, Freg / Fref since 2026-12-22 (`gui/test_form.py` STEP_KEYS, `app._next_in_queue`). |
| Grid V / f step values filled from the play-in name (Vreg / Freg) | `f_ref` only | yes | `gui/test_form.py::_autofill_step` (PSS®E). |
| MOD / BENCH categories (keys `debug_*`) | yes | yes | |
| PRC-029-1 suite | yes | yes | Same run lengths and profiles. On purpose: PSLF 4 ms profile edges, PSS®E 0.1 ms. |
| PRC report fill | shared | shared | |
| PRC tab button that opens the PRC-029-2 standard PDF | yes | no | PSLF since 2026-12-15: `STANDARDS\PRC-029-2.pdf` beside `04_GUI_V3` (packaged by `make_dist`), `settings.PRC_STANDARD_PDF`, `gui/prc_panel._standard`. |
| MOD tab button that opens the MOD-026-2 standard PDF | yes | no | PSLF since 2026-12-22: `STANDARDS\MOD-026-2.pdf`, `settings.MOD_STANDARD_PDF` passed as the shared `ReportPanel(standard=...)` (none = no button, as the PSS®E app now). |
| PRC Profiles window (edit the profiles) + a t_stop per test | shared | shared | On purpose: PSLF rows are a step table (`V0` / `F0`, from 0 s, 4 ms ramps added); PSS®E rows are PLB breakpoints as written. |
| MQT (Model Quality Tests: PJM, SRP, MISO; checklist form, MQT tab, MQT Profiles window) | CAISO only | yes | PSLF since 2026-12-02 (branch `mqt-tests`, `MOD_PSLF\066_MARKDOWN\MQT_Tests_PSLF_Plan.md` §9): one region, CAISO (13 voltage / frequency playback tests on the loaded SAV, from 13 of the ERCOT workbooks in `MOD_PSLF\MQT_PROFILES\CAISO`); Resource type (wind tests), per-user profile edits and Overwrite Excel as PSS®E; no cases, SCR, Pref or faults. PSS®E since 2026-11-03 (`MOD_PSSE\markdowns\completed\MQT_Tests_Plan.md`). Pref and the 1-phase (L-G) fault since 2026-11-03; the L-G fault needs sequence data in the SAV (Training L07). SCR since 2026-11-03 (PJM DMDG §10.4: slack ZSORCE = MBASE / (MFO × SCR), MFO / X/R on the form). PAJ not built yet. Since 2026-11-05 (MQT v2, `MOD_PSSE\markdowns\MQT_V2_Plan.md`): tests are plans (`engine\mqt\plans`), and MISO's run each on its own operating point (SCR / P / Q / V, a case built by state estimation). Profiles since 2026-11-05: the region workbooks, read as they are; in `MOD_PSSE\MQT_PROFILES` since 2026-11-11 (moved from `MOD_COMMON\MQT_PROFILES`, so no longer shared with PSLF). MQT Profiles window since 2026-11-11: Save keeps edits per user, Overwrite Excel writes the workbook. ERCOT plan (24 tests) since 2026-11-11; a workbook no plan names becomes a test. |
| PRC plot branch override (Plot from / to bus) | yes | no | PSLF adds the branch meters to `prc.dyd` when the DYD has none. Since 2026-12-09 the PSLF PRC form has a POM bus list instead (buses between the units and the slack from the SAV, MPT HV bus by default; P/Q on its branch toward the slack, `engine/network.pom_branch`); MQT keeps Plot from / to bus. |
| PRC HVRT / LVRT cases: Lead and lag / Lead only / Lag only | yes | no | PSLF since 2026-12-09 (`vrt_cases`, `engine/prc/suite.selected_steps`). |
| PRC Resource type checked against the DYD before a run (wind turbine models vs PV / BESS; asks to run anyway) | yes | no | PSLF since 2026-12-10 (`engine/prc/suite.resource_mismatch`, `gui/app._launch`). |
| LVRT lag tap guard (PRC lag case) | no | yes | Deferred in the PSLF PRC plan (§0 #7). |
| Pre-run MPT tap check dialog (PRC) | no, on purpose | yes | PSLF logs the LTC band warning only (PSLF PRC plan §0 #8). |
| Lead / lag SE inside the plant controller's Q limits | no | no | On hold (`MOD_PSSE\markdowns\PRC029_Tests_Plan.md` §10). |
| Calculator | shared | shared | |
| Workers die with the GUI | shared | shared | |
| Inspect Case, Settings, Runs / Channels / PRC / Plot tabs | yes | yes | |
| Buses tab; Plot in a tab | no | no | Both removed from both apps 2026-12-02 (engineer): the plot is one plain area. |
| MQT tab Steps \| Report switch (the MOD tab's report tools in the MQT tab; tab order Runs, MOD, MQT, PRC, Channels) | yes | yes | Since 2026-12-02 (`gui/mqt_panel.MqtTab`, `Segment.Toolbutton` in each app's `gui/theme.py`; PSS(R)E: no switch in a build without MOD). |
| Compare (📌 Pin / 📂 Pin folder… / Compare tick on the Plot; reference dotted, kept in `user_settings.json` `compare_ref`) | yes | yes | Since 2026-12-02. PSLF shows it in the BENCH category only (2026-12-21; Align on step for PSCAD sits beside it there and alone in MOD), with the reference's name on a 📌's hover (`compact=True`; PSS®E keeps the "Ref: <name>" text). PSS®E draws the reference's V / f at the Bus picked; MQT added locations (POI / Slack / Units) get no reference yet. Plan: `MOD_PSLF_MARKDOWN\completed\Plot_Compare_Plan.md`. |
| Data tab: field CSVs and PSCAD `.psout` files plotted without a run (overlay / side by side, V base, shifts, Align on step, PSCAD channels per folder, start-up dropped); a field + PSCAD pair drawn over runs from that field file (picked in the Data tab or the Plots bar's PSCAD ▾ menu), and PSCAD files over any other run plot (PSCAD ▾, kept with the run, aligned on its t_step); Start at / Stop at (beside the Plots title) cut Runs / Data plots to a time window, Start at blank = where every trace has data; 💾 Save writes the plot shown to a PNG | yes | no | PSLF since 2026-12-21 (`gui/data_panel.py`, `gui/data_plot.py`; simulator-free, could move to MOD_COMMON). |
| Legend tick on the Plots bar (every plot shown; screen only; `user_settings.json` `plot_legend`) | yes | yes | Since 2026-12-03 (`mod_runner/gui/plot_panel.set_legends`). |
| Run plot legends "PSLF" / "Measured" / "PSCAD" (no quantity; screen and plot.png) | yes | no | PSLF since 2026-12-21 (`plots.set_trace_names`; PSS®E keeps the default "<quantity> (model)" / "(measured)"). |
| Y axes on every plot shown: labels V [p.u.] / Q [MVAr] / P [MW] / F [Hz], lined up; tick labels three decimals at most (no 1.000000034) | yes | no | PSLF since 2026-12-22 (`gui/plot_interact.tidy_y`, screen and 💾 Save; not plot.png). |
| MQT SCR test with a bolted fault before each SCR change (BPM-015 I-5.1.10; plan test `fault_cycles`) | no | yes | PSS®E since 2026-12-04 (MQT v2 step 5): MISO 5.1.10-1, 6 cycles at the POM, the SCR step at the clearing. PSLF has no SCR test (CAISO). |
| Plots ⧉ Pop out (the Plots panel in its own window, Dock or close to put it back) | yes | yes | Since 2026-12-03 (`mod_runner/gui/popout.py`). Both also pop out the MQT Tests list (PSLF since 2026-12-03, with the PSCAD overlays). |
| Step / Units plot titles Voltage [p.u.], Q [MVAr], P [MW], Freq. [Hz], lined up as if every tick were `-000.00`; frequency blue | yes | yes | Since 2026-12-03 (each app's `engine/prc/plots.py` ROWS + `mod_runner` `fixed_ylabel`; Units plot shared). |
| MQT PSCAD / TSAT overlays (form Overlay line: ticks, Files… = Overlays window, Start; `02_PLAY_IN\MQT\overlays.json`; drawn over each step and in its `plot.png`; shared reader `mod_runner/overlays.py`, `mhi-psout`) | PSCAD only | yes | PSS®E on branch `mqt-overlays` (`MOD_PSSE\markdowns\MQT_V2_Plan.md` §6; not on master yet). PSLF since 2026-12-03 (`MOD_PSLF\markdowns\MQT_Tests_PSLF_Plan.md` §10): PSCAD only (no TSAT for now), the file's POC signals over the POC traces; no POI line, Add POI / Slack / Units ticks or Bus choice. Same: one plot Start, offset-only Files…, PSCAD black dashed, axes fit the overlays. |
| MQT form 2026-12-03 tweaks: SCR box / case on a second row line, POI on the Region row | n/a | yes | PSLF's CAISO list has no SCR rows or cases, and no POI line. |
| Plot bus choice (V / f of any bus on a PRC / MQT step; every bus's V / f recorded) | no | yes | PSS®E since 2026-11-11 (`engine/plot_bus.py`, Bus dropdown above the plot). |
| Model internal states in `channels.csv` (units' REGC / REEC and the plant controller's STATEs + VARs) | no | yes | PSS®E: unit models since before 2026-11; plant controller STATEs since 2026-11-13 (`<model>_STATE<n>`, e.g. REPCA1_STATE3 = Q PI integrator). PSLF records only each model's own output channels (repc_a qref / vreg / pbra …, reec_a iqcm …); no way to add a model's states checked yet. |
| SCR on the line at the slack (slack ZSORCE stiff) | no | yes | PSS®E since 2026-11-11: **SCR at** on the MQT and State Estimation forms. |
| Picking a run in Runs plots it (no Show needed) | yes | yes | PSLF since 2026-11-02. App-side (`gui/app.py::_run_picked` + `theme.on_pick`), not in the shared `runs_panel.py`. |
| MOD tab (was Report: parameter tables, steady-state tables, Add plots from saved runs) | shared | shared | PSS®E since 2026-12-02 (`MOD_PSSE\markdowns\completed\Report_Tab_Plan.md`), MOD builds only. On purpose: PSS®E Table 4-1 also accepts the SAV's own QT / QB, Table 4-3 also the machine MBASE. Catalogues differ (PSLF: DYD keys; PSS®E: 31 DYR models by position). Relay tables (lhvrt / lhfrt, VTGTPAT / FRQTPAT) checked by neither. |
| Convert tab (DYD reformat, Add Meters 2026-12-05; repc_b → repc_d / repc_e, repc_d → repc_e 2026-12-15; Verify in PSLF removed 2026-12-02) | yes | no | PSS®E DYR tool planned: `MOD_PSSE\markdowns\DYR_Conversion_Tool.md`. |
| PPC bus / id overrides (`mon_bus`, `ppc_id`) | yes | n/a | PSS®E controllers are bus-based. |
| Build without MOD (BENCH / PRC only) | no | yes | `settings.WITH_MOD`, `build.bat` prompt. |
| MQT hidden (no MQT category, tab, Profiles button or play-in folder) | yes | no, on purpose | PSLF only (engineer, 2026-12-03): `settings.WITH_MQT = False`; a build made so has no `MQT_PROFILES` and ends `_no_MQT`. |
| Packaging (`08_BUILD`) | yes | yes | Both specs add `MOD_COMMON` to `pathex`. |
| User guide for the packaged zip | yes | README only | |
| Training guide | shared | shared | `MOD_COMMON\markdowns\Training\` (moved from `MOD_PSSE` 2026-10-29). General lessons from either app go here. |
