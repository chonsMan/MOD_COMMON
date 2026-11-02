# Parity ledger: PSLF and PSS®E Test Runners

Started 2026-10-27. This is the one place to see what each app has. When a feature is added to one app, add or update
its row here in the same change. Background and the history of the move: `MOD_PSLF\06_MARKDOWN\PSLF_PSSE_GUI_Parity_Plan.md`.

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
| `calculator.py`, `gui/calculator.py` | Calculator; PSLF passes its own MVA-base equations (`mva_equations`), PSS®E uses the defaults | 2026-10-27 |
| `gui/proc_guard.py` | workers die with the GUI (Job Object) | 2026-10-27 |
| `prc/report.py` | PRC-029-1 Evidence Summary fill; uses the app's own `engine.prc.plots` / `engine.prc.suite` | 2026-10-27 |
| `gui/profile_editor.py` | PRC Profiles window; the app passes its profiles, check, preview and help (`engine.prc.suite`) | 2026-10-28 |

Shared modules import the running app's `settings`, `gui.theme` and `engine.*`, so each app keeps those names.

## Features

| Feature | PSLF | PSS®E | Notes / simulator facts |
|---|---|---|---|
| Flat Run, Vref / Vreg / Fref / Freg Step | yes | yes | Fref: PSLF writes `2 − f_ref/f_base`; PSS®E sets `1 − f_ref/f_base`. |
| Feed forward (Vref / Fref) | yes | yes | on purpose: PSLF plays the profile offset to the solved case (`vbias` 999); PSS®E plays it absolute. |
| 3-phase fault test | yes ("3-Phase Fault") | yes ("Bump Test") | |
| Comment out frequency relays on the fault test | yes | yes | |
| State Estimation tool (control modes, measure at slack, lead / lag, MPT tap, regulated bus, POM lookup) | yes | yes | |
| SE 5 % rule asks before saving units past SAV limits | yes | no | PSS®E allows the 5 % with no warning. |
| Play-in initialization | yes | yes | |
| Grid playback record: the slack's generator record commented out, a new one written | yes | yes | Since 2026-10-29 for PSLF. PSLF writes a new gencls (mva, h, d, ra, lppd + `plyfil`); PSS®E appends PLBVF1. The PSLF run stops on "Unable to open playback file" and when the played signal doesn't move; PSS®E has `missing_plb`. |
| SE non-convergence names the P0 vs PMIN..PMAX range | no | yes | PSLF says only "power flow did not solve". |
| Grid V / f step values filled from the play-in name (Vreg / Freg) | `f_ref` only | yes | `gui/test_form.py::_autofill_step` (PSS®E). |
| MOD / DEBUG (PSS®E: BENCH) categories | yes | yes | |
| PRC-029-1 suite | yes | yes | Same run lengths and profiles. On purpose: PSLF 4 ms profile edges, PSS®E 0.1 ms. |
| PRC report fill | shared | shared | |
| PRC Profiles window (edit the profiles) + a t_stop per test | shared | shared | On purpose: PSLF rows are a step table (`V0` / `F0`, from 0 s, 4 ms ramps added); PSS®E rows are PLB breakpoints as written. |
| PRC plot branch override (Plot from / to bus) | yes | no | PSLF adds the branch meters to `prc.dyd` when the DYD has none. |
| LVRT lag tap guard (PRC lag case) | no | yes | Deferred in the PSLF PRC plan (§0 #7). |
| Pre-run MPT tap check dialog (PRC) | no, on purpose | yes | PSLF logs the LTC band warning only (PSLF PRC plan §0 #8). |
| Lead / lag SE inside the plant controller's Q limits | no | no | On hold (`MOD_PSSE\06_MARKDOWN\PRC029_Tests_Plan.md` §10). |
| Calculator | shared | shared | |
| Workers die with the GUI | shared | shared | |
| Inspect Case, Settings, Runs / Channels / PRC / Plot / Buses tabs | yes | yes | |
| Diagram button (SLD → PNG) | no | yes | PSLF has `.drwx` one-lines; no export path checked yet. |
| Report tab (parameter tables, steady-state tables) | yes | no | PSS®E `07_REPORT_TABLES` has only a catalogue folder. |
| Convert tab (DYD reformat + Verify in PSLF) | yes | no | PSS®E DYR tool planned: `MOD_PSSE\06_MARKDOWN\DYR_Conversion_Tool.md`. |
| PPC bus / id overrides (`mon_bus`, `ppc_id`) | yes | n/a | PSS®E controllers are bus-based. |
| Build without MOD (BENCH / PRC only) | no | yes | `settings.WITH_MOD`, `build.bat` prompt. |
| Packaging (`08_BUILD`) | yes | yes | Both specs add `MOD_COMMON` to `pathex`. |
| User guide for the packaged zip | yes | README only | |
| Training guide | shared | shared | `MOD_COMMON\06_MARKDOWN\Training\` (moved from `MOD_PSSE` 2026-10-29). General lessons from either app go here. |
