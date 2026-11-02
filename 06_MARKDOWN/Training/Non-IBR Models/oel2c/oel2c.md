# oel2c — IEEE OEL2C over-excitation limiter

**What it is.** The IEEE Std 421.5-2016 type OEL2C limiter. It protects the generator field (or exciter field) from
overheating. Above an instantaneous level it limits at once. Between the thermal level and the instantaneous level
it allows a temporary overload for a time that gets shorter as the overload grows (an inverse-time
characteristic), then pulls the current back to the thermal limit.

Source: PSLF Dynamics Data manual, part 2, `oel2c` (pp. 138–142).

## Where it sits

| Direction | Signal | To / from |
|---|---|---|
| In | one of: field current, field voltage, exciter field current (Vfe), exciter field voltage (Efe) | the generator / exciter (chosen by `flag1`) |
| Out | Voel | the exciter (esac7c `OEL_flag` picks where it enters) |

## Block diagram

![oel2c block diagram (PSLF manual)](oel2c_block_diagram.png)

*From the PSLF Dynamics Data manual.*

1. **Input scaling.** The chosen signal is multiplied by KSCALE and filtered (TRoel) to give **Ipu**, the input in
    p.u. of its *rated* value. Every other OEL parameter is in p.u. of rated.
2. **Error.** Ierr = Iref − Kact·Ipu + Ibias. While the limiter is inactive, Ibias = Ireset (a large number), so
    Ierr is large and positive, and the PID output sits at its upper limit (0 here, so Voel = 0).
3. **Timer (bottom).** IERRinv2 = K2 · [(Ipu / ITFpu)^c2 − 1], limited to VINVmin..VINVmax. It is integrated into
    Tlim. Above ITFpu the timer counts up; below, it counts down (cools).
4. **Reference.** Iref starts at **Iinst** (the instantaneous limit). When Tlim reaches TFCL, Terr = TFCL − Tlim ≤ 0
    and Iref ramps down (Krd) to **Ilim** (the thermal limit). When the overload clears and the timer cools, Iref
    ramps back up (Kru).
5. **Activation logic (note a).** Ibias drops to 0 (the limiter takes over) when Terr ≤ 0, or when Iact > Iref for
    longer than Ten. That second condition is the instantaneous limit.
6. **Output.** A PID (KPoel, KIoel, KDoel) and two lead-lags produce Voel, a negative signal that lowers the
    exciter's voltage demand.

## Parameters by function

| Group | Parameters | Notes |
|---|---|---|
| Input | `flag1`, `KSCALE`, `TRoel`, `Kact` | flag1: 0 field current, 1 field voltage, 2 exciter field current Vfe, 3 exciter field voltage Efe. KSCALE converts the input to p.u. of rated. |
| Levels | `Iinst`, `ITFpu`, `Ilim` | Instantaneous limit, timer pickup, thermal limit (p.u. of rated). |
| Timer | `K1`, `c1`, `K2`, `c2`, `VINVmax`, `VINVmin`, `Fixedru`, `Fixedrd`, `TFCL`, `Tmax`, `Tmin`, `KFB` | The inverse-time curve and its integrator. |
| Reference ramp | `Krd`, `Kru`, `KZRU`, `sw1`, `TAoel` | How fast Iref moves between Iinst and Ilim. |
| Activation | `Ireset`, `Ten`, `Toff`, `ITHoff` | Ibias logic (note a). |
| Regulator | `KPoel`, `KIoel`, `KDoel`, `TDoel`, `VOELmax3`, `VOELmin3` | PID and its limits. |
| Lead-lags | `TC1oel`, `TB1oel`, `TC2oel`, `TB2oel`, `VOELmax1`, `VOELmin1`, `VOELmax2`, `VOELmin2` | Zero time constants = pass-through (limits still enforced). |

## How to read it

- **Convert the levels into the input's own units:** level ÷ KSCALE. With flag1 = 2, rated Vfe = 1 / KSCALE.
- **Time to thermal limit.** With Fixedru = 0 and K2 > 0, the timer must count TFCL:

    > t = TFCL / IERRinv2 = TFCL / min(K2 · [(Ipu / ITFpu)^c2 − 1], VINVmax)

    So the shortest time is TFCL / VINVmax, reached when K2 · [(Ipu / ITFpu)^c2 − 1] ≥ VINVmax. Below ITFpu the
    limiter never acts on time.

- **Three regions.** Ipu ≤ ITFpu: no action. ITFpu < Ipu < Iinst: inverse time, then back to Ilim.
    Ipu ≥ Iinst: limit after Ten.
- **Initialization.** At a normal operating point Ierr must be positive (note d). PSLF warns otherwise. A large
    Ierr (≈ Ireset) at t = 0 is normal and means the limiter is inactive.

## PSLF notes

- Output channels: `voel`, `Ipu`, `Ierr`, `Iref`.
- "Fix bad data" raises TRoel and TAoel to at least 4·Δt and swaps reversed limits.
- The OEL acts only if the exciter's OEL flag is set (esac7c `OEL_flag` = 1–4).

## Checklist

1. Confirm `flag1` (which signal) and compute rated input = 1 / KSCALE. Check it against the machine's rated field
    (or exciter field) current from the data sheet.
2. Convert Iinst, ITFpu and Ilim into the input's units and into MVAr at rated power and voltage if you can.
3. Draw the inverse-time curve and find the shortest time (TFCL / VINVmax).
4. Check the initial Ipu (percent of rated) and that Ierr starts positive.
5. Confirm the exciter's OEL flag is on.

## Plant examples

- [Hanford CT Units](../Hanford%20CT%20Units/Hanford_CT_Units.md#oel2c-at-hanford)
