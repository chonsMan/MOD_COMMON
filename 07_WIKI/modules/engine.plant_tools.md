---
type: module
module: engine.plant_tools
area: app
source: MOD_PSSE\04_GUI_V1\engine\plant_tools.py
source_sha: 6708eac221b2
updated: 2026-12-02
tags: [module, app]
---
# engine.plant_tools

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\plant_tools.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/plant_tools.py)  ·  427 lines  ·  v1 (from 03_COMMON_SCRIPTS\Plant_Tools.py, fixed)

> **Purpose:** Online units, PPC detection, channel setup and reading the .out into the standard results table
>
> **Notes:** PPC families (all verified on 36.6)
> "repca"  -> REPCA1 / REPCAU1 / REPCTA1 / REPCC: the unit's WAUX model. Addressed by unit bus + id
> (change_wnmod_var). ICON M = regulated bus, M+1/M+2 = monitored branch, M+3 = circuit id.
> "plntbu" -> PLNTB1 / PLNTBU1 / HPLNTDU: a bus model on a plant bus, reached through each unit's WAUX
> model (REAX4BU1, REAXDU ...) whose ICON M is that bus. Addressed by bus + model
> (change_cctbusomod_var). Same ICON layout as REPCA1. PLNTBU1 is the user-model (USRBUS) form
> of the library's PLNTB1 (36.3, DYR record IBUS 'PLNTB1' ...); the two are treated the same.
> VAR 1 = Vref (absolute p.u.), VAR 3 = Freq_ref (p.u. deviation) for both families (36.6 Model Library:
> REPCC 27.4, PLNTB1 36.3, HPLNTDU 36.4, REAXDU 27.2).
> A plant can have several instances (a REPCA1 / REPCC on each unit, or one HPLNTDU per unit as in the EdSan
> Edwards cases): all are kept in PpcInfo.instances and every one gets the Vref / Fref step. The first is the
> primary: POM branch, Vref0 and the plots.
> Controller MVA base (PpcInfo.mva, for the Calculator): REPCA family = the unit's MBASE; PLNTB1 / PLNTBU1 = CON J+27,
> 0 = system base; HPLNTDU = CON J+57, 0 = sum of its units' MBASE. Verified 2026-10-20 as Line P / Plant_ref
> at strt_2 on E4 (156.2), E1B (304.95), S1 (46.15 / 43.56) and Gemini (100).
> Channels are added with identifiers (poc_v, g500_1_p, ...) so results never depend on channel order.
> Every unit's generator (WGEN, e.g. REGCA1) and electrical control (WELEC, e.g. REECC1) models also get all
> their STATEs and VARs (`<unit` `key>_<model>_STATE<n>` / `_VAR<n>`, n from 1 = K / L), for debugging; they go to
> channels.csv only. Names from the 36.6 Model Library where listed in UNIT_MODEL_NAMES. The plant
> controller(s) get all their STATEs and VARs too (`<model>_STATE<n>` / `_VAR<n>`; STATE_NAMES, VAR_NAMES).
> Units in the .out: branch P/Q MW/MVAr; machine P/Q p.u. on the system base; bus frequency p.u. deviation.

**Imports:** nothing in the wiki
**Imported by:** [[engine.disturbances]], [[engine.initial_conditions]], [[engine.lag_tap_guard]], [[engine.run_test]], [[engine.state_estimation]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `PpcInfo` | 83 |  |
| def | `_strip` | 125 |  |
| def | `get_online_units` | 130 | All in-service machines (slack included): [{key, bus, id, name, mbase, slack}, ...]. |
| def | `slack_unit` | 144 |  |
| def | `find_bus_models` | 152 | Buses of every `IBUS 'USRBUS' 'MODEL'` (user model) or `IBUS 'MODEL'` (library model, e.g. PLNTB1) record in a |
| def | `_branch_from_icons` | 161 |  |
| def | `_instance` | 168 |  |
| def | `detect_ppc` | 174 | Find the plant controller(s) after dyre_new: every instance, the first is the primary. Raises if none or an |
| def | `_check_models_attached` | 229 | Raise a clear error when no unit (slack aside) got a generator model from the DYR: PSS(R)E attaches a DYR record |
| def | `_bus_model_mva` | 255 | MVA base of a PLNTB1 / PLNTBU1 / HPLNTDU (Model Library 36.3 note 1 / 36.4 note 3): its plant MVA CON (PLNTB1 |
| def | `_base_kv` | 267 |  |
| def | `apply_pom_override` | 274 | Advanced POM branch fields replace the PPC's monitored branch (for channels and the state estimation). |
| def | `setup_channels` | 289 | Add the standard channels (POC + every online unit), every in-service bus's voltage and frequency (`BUS<n>_V` / |
| def | `collect_channels` | 374 | Read the .out. Returns (results DataFrame, channel_map, all-channels DataFrame). |
| def | `export_all_channels` | 418 | channels.csv (every channel exactly as PSS(R)E recorded it) + channels.json (one entry per column). |
<!-- auto:end -->

## In context

Online units, PPC detection ([[ppc-families]]), channels and results ([[results-and-channels]]).
