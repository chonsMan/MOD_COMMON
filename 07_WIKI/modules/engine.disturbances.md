---
type: module
module: engine.disturbances
area: app
source: MOD_PSSE\04_GUI_V1\engine\disturbances.py
source_sha: 85e7d4724494
updated: 2026-11-06
tags: [module, app]
---
# engine.disturbances

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\disturbances.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/disturbances.py)  ·  121 lines  ·  v1 (step logic from MOD_026_Vref_v1.py and MOD_027_Fref_v1.py)

> **Purpose:** Apply the test step at t_step
>
> **Notes:** Both PPC families use the same VAR numbers (1-based, relative to the model's first VAR):
> VAR 1  Vref      absolute, p.u.
> VAR 3  Freq_ref  p.u. frequency deviation; a grid at f_ref looks like Freq_ref = 1 - f_ref / f_base
> VAR 4  Plant_ref absolute, p.u. on the plant controller MVA base (PpcInfo.mva); MQT Pref steps
> REPCA1 / REPCAU1 / REPCC: change_wnmod_var(unit bus, unit id, model, VAR, value)
> PLNTB1 / PLNTBU1 / HPLNTDU: change_cctbusomod_var(plant bus, model, VAR, value)
> The step goes to every instance of the plant controller (PpcInfo.instances), e.g. one HPLNTDU per unit.
> Vreg / Freg have no step here: the grid is played back by PLBVF1 (engine/playback.py).
> Bump test (registry kind "fault"): dist_3phase_bus_fault / dist_clear_fault, as the IBR Test Tool's bump
> test. UNITS 1 = fault admittance in MVA; a bolted fault is PSS(R)E's default [0, -2E11].
> MQT 1-phase fault: dist_scmu_fault_3 (line-to-ground, phase A), which works out the equivalent positive
> sequence fault admittance from the case's sequence data. Not dist_bus_fault_3 (the IBR tool's): it applies
> its VALUES 1-2 as a balanced shunt, so 0 / -2E11 is a bolted 3-phase fault (checked on Swift Air and Scatter
> Wash 2026-11-03); its L-G entries only set how phase voltages are reported.
> "Comment out frequency relays": a copy of the DYR in the run folder with every FRQ* record commented out
> (as the PRC voltage tests do); the original DYR is never changed.

**Imports:** [[engine.plant_tools]], [[engine.playback]]
**Imported by:** [[engine.run_test]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_set_var` | 33 |  |
| def | `apply_vref` | 43 |  |
| def | `apply_fref` | 49 |  |
| def | `apply_pref` | 55 | MQT Pref: Plant_ref = mw / the controller's MVA base, on every instance. |
| def | `apply_fault` | 64 | 3-phase fault at bus. r, x: fault impedance in p.u. on the system base; 0 / 0 = bolted. |
| def | `has_sequence_data` | 77 | True when the case has sequence data (seqd_2 builds the sequence matrices; ierr 4: data requirements not met). |
| def | `apply_fault_1ph` | 82 | Line-to-ground fault (phase A) at bus, from the case's sequence data. r, x: fault impedance in p.u. on the |
| def | `clear_fault` | 92 |  |
| def | `comment_frq_relays` | 99 | Copy dyr to `<run_dir>\<dyr>_nofrq.dyr` with every FRQ* relay record commented out. |
<!-- auto:end -->

## In context

The step a test applies at t_step: Vref / Fref / Pref VARs on every controller instance ([[ppc-families]]), 3-phase and L-G faults, and the copy of the DYR with FRQ* relays commented out. Used by [[mod-tests]], [[mqt]].
