---
type: workflow
sources:
  - MOD_PSSE/V2_SCRIPTS/Plant_Tools_v2.py
  - MOD_PSSE/V2_SCRIPTS/plots_v2.py
  - MOD_PSSE/V2_SCRIPTS/MQT/
  - MOD_PSSE/V2_SCRIPTS/PRC/
  - MOD_PSSE/CLAUDE.md (Folder rules, V2_SCRIPTS)
  - MOD_PSLF/V3_SCRIPTS/
  - MOD_PSLF/06_MARKDOWN/MQT_Tests_PSLF_Plan.md (section 8)
updated: 2026-11-21
tags: [workflow, standalone, mqt, prc, pslf]
---
# Standalone V2 / V3 scripts (no GUI)

`MOD_PSSE\V2_SCRIPTS` (commit 9db13f3, 2026-11-21): one plain Python script per built [[mqt]] test and per
[[prc-029-1]] test, written like the engineer's V1 scripts (`00_DO_NOT_ALTER\V1_SCRIPTS`, skeleton
`MOD_026_Vref_v1.py`). They run in PSS®E 36.6 / `PSSPY314` from the project `.venv`, without the app.

## Layout

| Path | What |
|---|---|
| `Plant_Tools_v2.py` | From `Plant_Tools_v1`: `findSlack`, `findOnlineGens`, `find_ppc` (every [[ppc-families]] type, primary first), `set_ppc_var`, faults, Pref steps, SCR (`set_scr`), PLBVF1 `.plb` / playback DYR, workbook readers |
| `plots_v2.py` | From `plots_v1`: `plot_poc` draws POC V / P / Q / f with what the test did (played trace, fault window, Pref, SCR steps) |
| `MQT\<REGION>\<REGION>_<test id>_v2.py` | PJM 9, SRP 16, MISO 19, ERCOT 21 (PAJ not built in the app either) |
| `PRC\PRC_029_{HVRT,LVRT,HFRT,LFRT}_v2.py` | Profiles typed in the script; HVRT / LVRT take `condition` "lead" / "lag" |

## Using one

1. Open the script; set the USER INPUT block: `psse_case`, `psse_dyr` (in `02_WRK_DIR\01_MODELS`), extras such as
   `fault_bus`, `mfo` / `xr` (SCR tests), `condition` (PRC), `sav_fig` (1 saves the PNG, 0 shows it).
2. Run it. Output goes to `02_WRK_DIR\_runs\_v2_scripts\MQT\<REGION>\<id>` or `...\PRC\<TEST>[_<condition>]`
   ([[workspace-and-folders]]), never beside the models.

## Rules (same as the app)

- MQT profiles are read from the [[mqt-profile-workbooks]] at run time, read only.
- The case is run as given: MISO operating points ([[mqt-plans-and-operating-points]]) and the PRC full lead / lag
  cases ([[state-estimation]]) are built in the app; each script's header says which case it expects.
- Playback / SCR tests comment out every GENCLS and play the grid with [[plbvf1-playback]] (1.0 p.u. in a profile
  means the slack's source voltage V0; other values are absolute). PRC voltage tests also comment out FRQ* relays and
  abort if the slack voltage is outside 0.85-1.15 p.u.
- SCR tests set the slack's ZSORCE = MBASE / (MFO × SCR) at the X/R ([[scr-and-zsorce]]).
- DELT 0.002 s; at most 100k recorded samples.

## Checked (2026-11-21, by Claude)

Ran one of each kind on Robin ES (`Robin_SCR3_SAV.sav`) and Scatter Wash: flat run, SRP 4_2 3-phase fault, PJM HFRT,
PJM Pref, MISO 5.1.10 SCR (MFO 400; stable to SCR 1.5, oscillates at SCR 1), PRC LVRT (Scatter Wash full lag), PJM
volt step up. SRP 4_17 1-phase fault stops cleanly on a case without sequence data. On Robin V0 = 1.0512 p.u., so
PJM's absolute 1.03 p.u. "step up" acts as a step down: the app's own rule (engine.mqt.suite `played`).

Plots draw the played trace to the end of the run, interpolated past the last profile row inside it (fixed
2026-11-21, MOD_PSSE 29f0b50; before, a PRC HVRT run of 300 s showed it only to 150 s).

## PSLF: `MOD_PSLF\V3_SCRIPTS`

The same set for PSLF (commit b32cac1, 2026-11-21): `pslf_PlantTools_v3.py`, `pslf_plots_v3.py` (from the PSLF V2
scripts in `MOD_PSLF\00_DO_NOT_ALTER\V2_SCRIPTS`, STEP 1 / 2 / 3 layout), `MQT\<REGION>\<REGION>_<test id>_v3.py` (the
same 65 tests, from the MOD_PSSE plans; the PSLF app has no MQT yet) and `PRC\PRC_029_{HVRT,LVRT,HFRT,LFRT}_v3.py`.
Each run folder `MOD_PSLF\02_WRK_DIR\_runs\_v3_scripts\...` is also the PSLF working directory. PSLF differences, from
the MQT spikes (`MOD_PSLF\06_MARKDOWN\MQT_Tests_PSLF_Plan.md` §8):

- The grid is the slack gencls rewritten to play `mqt.txt` / `prc.txt` (`"vbias"` / `"fbias"` 999); edges are 4 ms
  ramps; at most 19 000 recorded points (PSLF crashes above 20 000).
- Case SCR = the slack gencls ra / lppd (inputs `grid_scr`, `mfo`, `xr`; MISO SCR 3 tests default to 3); SCR changes
  during the run go on the one POC - slack line and may only weaken the grid.
- Pref on repc_d / repc_e only (`pref` = MW / MVA base); repc_a/b/c stop with a message (not checked in PSLF).
- L-G fault = `Fault_Type 1`; without sequence data its depth can't be trusted (the script warns).

Checked 2026-11-21 on Crimson (repc_d) by Claude: flat run, SRP 4_2 fault, SRP 4_17 L-G (POC V1 0.98, as the spike),
PJM volt step up and HFRT, PJM Pref (P follows at the plant's ramp rate), MISO 5.1.10 SCR (SCR 3 settles at 0.98546
p.u., spike 0.98557; unstable at SCR 1.5 with X/R 5), MISO 5.1.2 at grid SCR 3, PRC LVRT and HFRT.

`04_GUI_V1` imports nothing from `V2_SCRIPTS`, and `04_GUI_V3` nothing from `V3_SCRIPTS`. Related: [[engine.plant_tools]], [[engine.mqt.suite]], [[engine.prc.suite]].
