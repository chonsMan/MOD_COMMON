# esac7c — IEEE AC7C excitation system (AVR + AC rotating exciter)

**What it is.** The IEEE Std 421.5-2016 type AC7C excitation system: a PID voltage regulator driving an alternator
(AC rotating exciter) whose output is rectified to supply the generator field. It is used for modern digital
regulators on brushless or static-rectifier excitation. It is also the "hub" where the PSS, OEL and UEL signals
enter the voltage control loop.

Source: PSLF Dynamics Data manual, part 1, `esac7c` (pp. 244–248).

## Where it sits

| Direction | Signal | To / from |
|---|---|---|
| In | Vcomp (compensated terminal voltage), Ifd (`ladifd`), speed | the generator (genqec) |
| In | Vsig (stabilizing signal) | the PSS (pss2c) |
| In | Voel, Vuel | the OEL (oel2c) and UEL (uel2c) |
| Out | Efd (field voltage) | the generator |
| Out | Vfe (signal proportional to exciter field current) | the OEL, when its input is Vfe |

## Block diagram

![esac7c block diagram (PSLF manual)](esac7c_block_diagram.png)

*From the PSLF Dynamics Data manual.*

Follow the signal from left to right:

1. **Voltage error.** Vcomp is filtered (Tr) and compared with Vref. The PSS signal and, depending on the flags, the
    OEL / UEL signals are added here.
2. **PID regulator** (Kpr, Kir, Kdr, Tdr), limited to Vrmax / Vrmin. Its output Vc is the field-current demand.
3. **HV / LV gates.** Other places the OEL and UEL can act, depending on `OEL_flag` / `UEL_flag`.
4. **Field-current loop.** Vc is compared with feedback from the exciter field current (Kf2·Vfe), the field voltage
    (Kf1·Efd) and a rate feedback (sKf3 / (1 + sTf)). The amplifier (Kpa, Kia) produces Va, limited to Vamax / Vamin.
5. **Power source.** Va is multiplied by Vp, the power available to the rectifier. With SW1 = 0, Vp comes from a
    constant source Kp (a permanent-magnet generator, PMG). With SW1 = 1, it comes from the terminal voltage and
    current (bus-fed), so a fault also reduces the ceiling.
6. **AC rotating exciter** (lower diagram). Efe drives the exciter field through Te. Saturation Se(Ve) and armature
    reaction Kd·Ifd load it down. The exciter voltage Ve is limited by Vfemax (the exciter field current limit) and
    Vemin. Rectifier commutation (Kc) reduces the output: Efd = Ve · Fex(In), with In = Kc · Ifd / Ve.

## Parameters by function

| Group | Parameters | Notes |
|---|---|---|
| Sensing | `tr` | Voltage transducer filter. |
| Voltage regulator (PID) | `kpr`, `kir`, `kdr`, `tdr`, `vrmax`, `vrmin` | Integral action gives zero steady-state error on Vcomp. |
| Field-current regulator | `kpa`, `kia`, `vamax`, `vamin`, `kf1`, `kf2`, `kf3`, `tf` | Kf2 is the exciter field current feedback. Kf3 / Tf is rate feedback (Kf3 = 0 disables it). |
| Power source | `sw1`, `sw2`, `kp`, `angp`, `ki`, `xl`, `kc1`, `vbmax`, `kr` | SW1 = 0: PMG / constant source. SW1 = 1: bus-fed. |
| Negative capability | `kl` | Lower limit on Vr is −Kl·Vfe. |
| Exciter | `ke`, `te`, `kc`, `kd`, `vfemax`, `vemin`, `e1`, `se1`, `e2`, `se2` | Kc = rectifier loading, Kd = demagnetizing (armature reaction). Vfemax = exciter field current limit (0 = off). |
| Options | `spdmlt`, `PSS_flag`, `OEL_flag`, `UEL_flag`, `SCL_flag` | Flags choose where PSS / OEL / UEL / stator current limiter signals enter (0 = not used). |

## How to read it

- **Steady state.** With integral action, Vcomp = Vref. The exciter's static equations are:
    - Vfe = Ve · (Ke + Se(Ve)) + Kd · Ifd, and in steady state Vfe = Efe = Va · Vp.
    - Efd = Ve · Fex(In), where In = Kc · Ifd / Ve and Fex is the IEEE rectifier regulation curve:
        - In ≤ 0.433: Fex = 1 − 0.577 In
        - 0.433 < In ≤ 0.75: Fex = √(0.75 − In²)
        - 0.75 < In ≤ 1: Fex = 1.732 (1 − In)

    These let you check the initial values in a run by hand.

- **Field forcing.** On a large voltage error the PID saturates, and Va runs to Vamax. The rise in Efd is then
    limited by the exciter time constant Te and by Vfemax.
- **Ceiling.** Vfemax caps the exciter field current: Ve ≤ (Vfemax − Kd · Ifd) / (Ke + Se(Ve)). With a PMG source
    (SW1 = 0), the ceiling does not drop when the terminal voltage drops during a fault.
- **Where the limiters act.** `OEL_flag` / `UEL_flag` = 1 adds Voel / Vuel at the first summing junction (a
    "takeover" by summation). Other values move them to the HV / LV gates.
- **Vemin = 0** means the exciter cannot produce negative field voltage. Efd sits at 0 when the regulator pushes hard
    down.

## PSLF notes

- Output channels: `ifd`, `vf`, `vc`, `va`, `vfe`, `efe`, `vr`, `vp`.
- "Fix bad data" raises Te, Tf, Tr and Tdr to at least 4·Δt and swaps reversed limits.
- Vref is stored on the generator (`GeneratorInitialConditions[k].Vref`). A Vref step is a direct change of that
    value.

## Checklist

1. Find the power source (SW1 / SW2, Kp): PMG or bus-fed?
2. Check the regulator gains and limits (Kpr / Kir, Kpa, Vamax / Vamin).
3. Check the exciter ceiling (Vfemax, Kd, Kc, saturation points).
4. Check which flags are on (`PSS_flag`, `OEL_flag`, `UEL_flag`) and that each matching model is in the DYD.
5. Check the initial Efd, Ifd, Vfe and Va in a flat run against the static equations above.

## Plant examples

- [Hanford CT Units](../Hanford%20CT%20Units/Hanford_CT_Units.md#esac7c-at-hanford)
