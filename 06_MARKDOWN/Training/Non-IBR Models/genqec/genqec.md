# genqec — synchronous generator

**What it is.** PSLF's high-accuracy synchronous machine model (WECC GENQEC specification, Q. Wang, 2020). It
represents the rotor's mechanics (inertia, speed, angle) and its electrical windings (field, dampers) on the d- and
q-axes, with saturation. It is the model every other machine model on the unit talks to: the exciter sets its field
voltage, the governor sets its mechanical power, and the limiters and stabilizer read its outputs.

Source: PSLF Dynamics Data manual, part 1, `genqec` (pp. 468–473).

## Where it sits

| Direction | Signal | To / from |
|---|---|---|
| In | Efd (field voltage) | the exciter (esac7c) |
| In | Pmech (turbine power) | the governor (ggov3) |
| In | network V / I | the load flow network |
| Out | Vcomp (compensated voltage), Ifd (field current, `ladifd`) | the exciter |
| Out | speed, Pe, Vt, P, Q | governor, PSS, UEL, relays |

## Block diagram

![genqec block diagram (PSLF manual)](genqec_block_diagram.png)

*From the PSLF Dynamics Data manual.*

How to read it:

1. **d-axis (top).** Efd drives the field flux ψfd through T'do. The damper winding (T''do) adds the sub-transient
    behavior. The flux is reduced by the armature current id through the reactances, and the field current Ifd
    (`ladifd`) is fed back to the exciter.
2. **q-axis (middle).** The same structure with two rotor circuits (T'qo, T''qo), driven only by the armature current
    (there is no q-axis field winding).
3. **Saturation (1 + Sa).** The air-gap flux ψag sets the saturation factor Sa, which multiplies the magnetizing
    paths on both axes.
4. **Mechanics (bottom).** The swing equation: (Pmech − Pe) / speed, integrated through 2H, gives speed; speed minus
    1 integrated gives the rotor angle. D adds damping proportional to the speed deviation.

## Parameters by function

| Group | Parameters | Notes |
|---|---|---|
| Base | `mva=` on the DYD record | All p.u. values are on this MVA base. If it is missing, the load flow `mbase` is used. |
| Inertia | `h`, `d` | H in seconds on the MVA base. D in p.u. P / p.u. speed. |
| Reactances | `ld`, `lq`, `lpd`, `lpq`, `lppd`, `lppq`, `ll` | Synchronous (Ld, Lq) > transient (L'd, L'q) > sub-transient (L''d, L''q) > leakage (Ll). All must be given. |
| Time constants | `tpdo`, `tppdo`, `tpqo`, `tppqo` | Open-circuit transient and sub-transient. All must be non-zero. |
| Saturation | `s1`, `s12`, `satflg` | S1 / S12 = saturation factor at 1.0 / 1.2 p.u. flux. satflg −1 none, 0 exponential, 1 scaled quadratic, 2 quadratic. |
| Stator | `ra` | Armature resistance. |
| Compensation | `rcomp`, `xcomp` | Vcomp = \|Vt − (Rcomp + jXcomp) It\|. Positive = line-drop compensation into the GSU; **negative = reactive droop**. |
| Field current | `kw` | Field current compensation factor (0 ≤ Kw < 1). |

## How to read it

- **Round rotor or salient pole?** Round rotor (gas and steam turbines): L'q is a real value, smaller than Lq, and
    T'qo is a real value. Salient pole (hydro): set L'q = Lq and T'qo very large (e.g. 999).
- **Inertia.** H is on the MVA base. Stored energy = H × MVA (MW·s). Low H (around 1.5–2 s) is typical of small,
    light, aeroderivative units. Low H means faster rotor swings and a higher local-mode frequency.
- **Saturation.** For scaled quadratic (satflg = 1), the manual gives Sa = B(ψag − A)² / ψag above A, with
    α = √(1.2·S12 / S1), A = (α − 1.2) / (α − 1), B = S1 / (1 − A)². Sa is zero below A.
- **xcomp sign.** A negative xcomp makes the AVR regulate a point *inside* the machine. Terminal voltage then sags
    as reactive output rises: Vt ≈ Vref − |xcomp| · Q / Vt. This is reactive droop, used so parallel units share VArs.
- **Initialization.** PSLF solves the load flow first, then works backward. From P, Q and V it finds the rotor angle,
    Efd and Ifd; from those the exciter and governor initialize their references. The report lists Efd, P, Q, angle
    and V'' for each machine.

## PSLF notes

- Output channels: `ang` (deg), `vt`, `efd`, `it`, `pg` (MW), `spd`, `qg` (MVAr), `fdbk`.
- `ifd` is not a genqec channel; the exciter (esac7c) records it.

## Checklist

1. Confirm the `mva=` base and that the load flow pmax / mbase agree with it.
2. Check the reactance order: Ld ≥ Lq > L'd, L'q > L''d, L''q > Ll.
3. Check that H is in the expected range for the machine type.
4. Note the satflg type and compute where saturation starts (A).
5. Note the rcomp / xcomp sign and size: it changes what voltage the AVR actually holds.

## Plant examples

- [Hanford CT Units](../Hanford%20CT%20Units/Hanford_CT_Units.md#genqec-at-hanford)
