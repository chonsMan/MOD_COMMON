# ggov3 — general governor model with GE gas-turbine control features

**What it is.** A PID governor plus turbine model for gas turbines, diesel engines, single-shaft combined cycles,
and simple steam or hydro units (note a). ggov3 is ggov1 with GE gas-turbine features added: a speed-tracking
filter, a nonlinear frequency filter, fuel-system dynamics and a test-signal generator. It sets the turbine's
mechanical power, Pmech, from three competing fuel demands: the speed governor, the acceleration limiter and the
load (temperature) limiter.

Source: PSLF Dynamics Data manual, part 1, `ggov3` (pp. 512–517).

## Where it sits

| Direction | Signal | To / from |
|---|---|---|
| In | speed, Pe | the generator (genqec) |
| In | Pref | the generator record (`GeneratorInitialConditions[k].Pref`), set at initialization |
| Out | Pmech | the generator |

## Block diagram

![ggov3 block diagram (PSLF manual)](ggov3_block_diagram.png)

*From the PSLF Dynamics Data manual.*

1. **Speed governor (bottom left).** Pref − speed − r × (droop signal) gives the speed error, with a deadband (db)
    and limits (maxerr / minerr). A PID (Kpgov, Kigov, Kdgov) gives **fsrn**. The droop signal is chosen by
    `rselect`: 1 electrical power, −1 valve stroke, −2 governor output, 0 isochronous.
2. **Supervisory load controller (Kimw).** A slow integral loop that moves Pref to hold Pe at Pmwset (note h).
    Pmwset is set to the initial Pe at initialization.
3. **Acceleration limiter (middle).** Limits the rate of speed rise to aset. It gives **fsra**.
4. **Load (temperature) limiter (top).** The reference **tlim = Ldref / Kturb + wfnl** is compared with the measured
    fuel flow (lagged by Tsa/Tsb and Tfload, a stand-in for exhaust temperature). A PI (Kpload, Kiload) gives
    **fsrt**, limited to 1.0 and rate-limited by rup / rdown.
5. **Low value select.** The fuel command **fsr = min(fsrn, fsra, fsrt)**, limited to vmin..vmax. The signals not
    in control track fsr so they don't wind up (note o).
6. **Actuator and turbine (right).** The valve (Tact, rate-limited to ropen / rclose) gives the fuel flow cfe (times
    speed when Flag = 1). Fuel system dynamics (Tcd / Tbd), transport delay Teng, then
    **Pmech = Kturb · (cfe − wfnl)**, through the lead-lag Tc / Tb, minus Dm × speed when Dm > 0.

## Parameters by function

| Group | Parameters | Notes |
|---|---|---|
| Base | `mwcap=` on the DYD record | All p.u. values are on this MW base (note b). Missing = the generator MVA base. |
| Droop | `r`, `rselect`, `tpelec` | r = 0.05 is 5 % droop: a 5 % speed change moves output by 1 p.u. (mwcap). |
| Speed error | `db`, `maxerr`, `minerr` | Deadband in p.u. speed. |
| Speed governor PID | `kpgov`, `kigov`, `kdgov`, `tdgov` | |
| Valve | `vmax`, `vmin`, `tact`, `ropen`, `rclose` | vmax ≤ 1.0. vmin should be between 0 and wfnl (minimum firing). |
| Turbine | `kturb`, `wfnl`, `tb`, `tc`, `teng`, `flag`, `dm` | Pmech = Kturb · (fuel flow − wfnl). |
| Load limiter | `ldref`, `tfload`, `kpload`, `kiload`, `tsa`, `tsb`, `rup`, `rdown` | Ldref sets the maximum output. A large Ldref disables it. |
| Acceleration limiter | `aset`, `ka`, `ta` | A large aset (e.g. 999) disables it. |
| Load controller | `kimw`, `pmwset` | Kimw = 0 disables it. Pmwset is overwritten at initialization. |
| Fuel system | `tbd`, `tcd` | Fuel-supply pressure dynamics (note p). |
| Filters | `ffa`, `ffb`, `ffc`, `dnrate`, `dnhi`, `dnlo` | Nonlinear frequency filter and speed-tracking filter (notes q–s). |
| Test signal | `t1`–`t5`, `n1`–`n5` | GE Mark V / VI test-signal synthesis (note t). |

## How to read it

- **Maximum power.** Two limits, both × mwcap:
    - the **valve limit**, Kturb · (vmax − wfnl), reachable only transiently;
    - the **load limit**, which in steady state is simply **Ldref** (the PI settles fuel flow at tlim, and
    Kturb · (tlim − wfnl) = Ldref).

    Steady-state Pmax = min(Ldref, Kturb · (vmax − wfnl)) × mwcap.

- **How far it overshoots.** The load limiter measures through slow lags (Tsa/Tsb, Tfload). On a large, fast
    request, the valve can open (at ropen) well past tlim before the limiter catches it. The overshoot can be close
    to the valve limit. Run it to see.
- **Initial fuel flow** = Pmech / mwcap / Kturb + wfnl must be ≤ 1.0 (note c). Otherwise PSLF warns and raises Kturb.
- **Pref is a speed reference.** With rselect = 1, at initialization Pref = 1 + r · Pe / mwcap. Raising Pref by
    ΔPref asks for ΔP = ΔPref / r p.u.
- **Droop in MW/Hz.** mwcap / (r × f0). Deadband in Hz = db × f0.
- **fsrt = 1.0 at t = 0** is normal when the unit is below its load limit: the limiter sits at its upper limit.

## PSLF notes

- Output channels: `pm` (MW), `fsr`, `fsrt`, `fsra`, `fsrn`, `tnhs`.
- "Fix bad data" raises zero or short time constants to 4·Δt. A Tb = 0 with Tc = 0 becomes a short lag (harmless).

## Checklist

1. Read `mwcap` (or note the MVA base is used) and compare it with the load flow pmax.
2. Compute the valve limit Kturb · (vmax − wfnl) and the load limit Ldref. The lower one × mwcap is the steady
    maximum.
3. Check whether the acceleration limiter (aset) and the speed-dependent limit (Dm < 0) apply.
4. Check the initial fuel flow is ≤ 1.0.
5. Note droop (MW/Hz), deadband (Hz) and whether Kimw is on.

## Plant examples

- [Hanford CT Units](../Hanford%20CT%20Units/Hanford_CT_Units.md#ggov3-at-hanford)
