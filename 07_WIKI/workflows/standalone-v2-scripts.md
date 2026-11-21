---
type: workflow
sources:
  - MOD_PSSE/V2_SCRIPTS/Plant_Tools_v2.py
  - MOD_PSSE/V2_SCRIPTS/plots_v2.py
  - MOD_PSSE/V2_SCRIPTS/MQT/
  - MOD_PSSE/V2_SCRIPTS/PRC/
  - MOD_PSSE/CLAUDE.md (Folder rules, V2_SCRIPTS)
updated: 2026-11-21
tags: [workflow, standalone, mqt, prc]
---
# Standalone V2 scripts (no GUI)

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

`04_GUI_V1` imports nothing from `V2_SCRIPTS`. Related: [[engine.plant_tools]], [[engine.mqt.suite]], [[engine.prc.suite]].
