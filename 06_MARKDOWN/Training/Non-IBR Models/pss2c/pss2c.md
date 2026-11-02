# pss2c — IEEE PSS2C dual-input power system stabilizer

**What it is.** The IEEE Std 421.5-2016 type PSS2C stabilizer. It adds a small signal to the AVR's voltage reference
that produces electrical torque in phase with rotor speed deviations, which damps rotor oscillations. "Dual input"
means it builds an *integral-of-accelerating-power* signal from speed and electrical power, which is clean of the
torsional noise a pure speed signal carries.

Source: PSLF Dynamics Data manual, part 2, `pss2c` (pp. 214–217).

## Where it sits

| Direction | Signal | To / from |
|---|---|---|
| In | input 1 (J1), input 2 (J2) | usually the generator's speed (J = 1) and electrical power (J = 3) |
| Out | Vst (`vs`) | the exciter's summing junction (esac7c `PSS_flag` = 1 → Vsig 1) |

Input codes J: 1 shaft speed, 2 bus frequency, 3 electrical power, 4 accelerating power, 5 bus voltage, 7 branch
current. A non-zero K takes the signal from that remote bus.

## Block diagram

![pss2c block diagram (PSLF manual)](pss2c_block_diagram.png)

*From the PSLF Dynamics Data manual.*

1. **Two washout paths.** Input 1 (speed) and input 2 (Pe) each pass through washouts (Tw1–Tw4), so the PSS
    responds only to changes, never to steady values.
2. **Integrating Pe.** Input 2 passes through Ks2 / (1 + sT7). With T7 large, this is an approximate integral of
    electrical power. Setting **Ks2 = T7 / (2H)** scales it to the same units as speed (the swing equation).
3. **Ramp-tracking filter.** Speed + Ks3 × (integral of Pe) passes through [(1 + sT8) / (1 + sT9)^m]^n. Then the
    integral of Pe is subtracted again. What is left is an "integral of accelerating power" signal (≈ speed), with
    the ramp-tracking filter removing torsional modes and making it insensitive to slow mechanical power ramps.
4. **Gain and phase.** Ks1, then up to four lead-lag stages (T1/T2, T3/T4, T10/T11, T12/T13). These compensate
    the phase lag between the AVR input and the electrical torque.
5. **Output limits and logic.** Vstmax / Vstmin cap the output. The output logic (note i) switches the PSS off when
    the filtered power drops below PPSSoff and back on above PPSSon.

## Parameters by function

| Group | Parameters | Notes |
|---|---|---|
| Inputs | `j1`, `k1`, `j2`, `k2`, `vsi1max`, `vsi1min`, `vsi2max`, `vsi2min` | Signal codes and input limits. |
| Washouts | `tw1`, `tw2`, `tw3`, `tw4` | Tw1, Tw3 > 0. Tw2 or Tw4 = 0 bypasses that washout. |
| Power integration | `t6`, `t7`, `ks2`, `ks3` | Ks2 = T7 / 2H is the standard setting. |
| Ramp tracking | `t8`, `t9`, `n`, `m` | n·m ≤ 10. T9 = 0 or n = 0 disables it. |
| Gain | `ks1` | The stabilizer gain. |
| Phase compensation | `t1`–`t4`, `t10`–`t13` | Lead-lags. |
| Output | `vstmax`, `vstmin` | Typical ±0.05–0.1 p.u. |
| Output logic | `PPSSon`, `PPSSoff`, `TPgfilt` | Power thresholds (p.u.) with hysteresis. Both 0 = always on. |

## How to read it

- **Phase lead.** Each lead-lag stage gives a phase of atan(ωT_lead) − atan(ωT_lag) at frequency ω. Compute it at
    the unit's local-mode frequency (typically 1–3 Hz). The PSS should supply about enough lead to cancel the
    exciter-plus-generator phase lag there.
- **Check Ks2.** Ks2 should be close to T7 / (2H). A mismatch leaves part of the mechanical power in the signal.
- **Limits.** In large disturbances the output sits on Vstmax / Vstmin, so the PSS contributes less than the
    small-signal gain suggests during the first swings.
- **On/off logic.** During a close-in fault Pe collapses. If the filtered Pe drops below PPSSoff, the PSS output is
    forced to zero until Pe recovers above PPSSon.

## PSLF notes

- Output channel: `vs`.
- "Fix bad data" sets TPgfilt, Tw1 and Tw3 to at least 4·Δt, and any non-zero Tw2, Tw4, T2, T4, T6, T7, T11 and T13
    to at least 4·Δt. **This can change the phase compensation**: check the PSLF report for "set to" messages.
- The PSS takes effect only if the exciter's PSS flag is set (esac7c `PSS_flag` = 1 or 2).

## Checklist

1. Confirm J1 / J2 (speed and Pe is the standard pair) and that K1 = K2 = 0 for local signals.
2. Check Ks2 against T7 / 2H.
3. Compute the phase lead at the local-mode frequency.
4. Check the PSLF report for time constants PSLF raised to 4·Δt.
5. Check the output limits and the PPSSon / PPSSoff thresholds against the unit's minimum load.
6. Confirm the exciter's PSS flag is on.

## Plant examples

- [Hanford CT Units](../Hanford%20CT%20Units/Hanford_CT_Units.md#pss2c-at-hanford)
