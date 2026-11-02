# uel2c — IEEE UEL2C under-excitation limiter

**What it is.** The IEEE Std 421.5-2016 type UEL2C limiter. It stops the generator absorbing too much reactive
power (running too far under-excited), which would risk loss of synchronism and stator end-core heating. The limit
is a piecewise-linear curve in the P–Q plane that is scaled with terminal voltage.

Source: PSLF Dynamics Data manual, part 2, `uel2c` (pp. 497–502).

## Where it sits

| Direction | Signal | To / from |
|---|---|---|
| In | Vt, Pg, Qg (and optionally an exciter signal Vf) | the generator |
| Out | Vuel | the exciter (esac7c `UEL_flag` picks where it enters) |

## Block diagram

![uel2c block diagram (PSLF manual)](uel2c_block_diagram.png)

*From the PSLF Dynamics Data manual.*

1. **Voltage bias.** Vt is filtered (Tuv) to Vtf, then: if Vtf > 1, u = Vtf; else if Vtf > Vbias, u = 1; else
    u = Vtf / Vbias.
2. **Scaling.** P is multiplied by F1 = u^−k1 and filtered (Tup) to give P'. The look-up table gives Q'(P'). Q' is
    multiplied by F2 = u^k2 and filtered (Tqref) to give **Qref**, the limit in p.u.
3. **Error.** Vuerr = Qref − Qtf, where Qtf is the filtered generator Q (Tuq). While the unit is inside its limit,
    Vuerr is negative.
4. **Regulator.** Vuerr times the gain reduction (Kfix, or Kadj with SW1 = 1) feeds a PI (Kul, Kui) limited to
    Vuimin..Vuimax. With Vuimin = 0, the output is zero until Vuerr goes positive.
5. **Output.** Two lead-lags (Tu1–Tu4) give Vuel, a positive signal that raises the exciter's voltage demand.

![UEL limit characteristic (PSLF manual)](uel2c_limit_curve.png)

*The limit curve, from the PSLF Dynamics Data manual. It must be in the fourth quadrant (P ≥ 0, Q ≤ 0). Beyond the
end points it continues the last segment.*

## Parameters by function

| Group | Parameters | Notes |
|---|---|---|
| Filters | `tup`, `tuq`, `tuv`, `tqref` | P, Q, V and reference filters. |
| Voltage scaling | `vbias`, `k1`, `k2` | k1 = k2 = 2 makes the limit scale with V² (constant-impedance shape). |
| Limit curve | `n`, `p1`..`p10`, `q1`..`q10` | Up to 10 points, p.u. on the machine MVA base. |
| Regulator | `kul`, `kui`, `vuimax`, `vuimin` | PI. |
| Gain reduction | `kfix`, `sw1`, `tadj`, `xq` | SW1 = 0 uses Kfix. SW1 = 1 uses Kadj, computed from Vt, P, Q and Xq. |
| Output | `tu1`–`tu4`, `vuelmax1`, `vuelmin1`, `vuelmax2`, `vuelmin2` | Lead-lags and limits. |
| Other | `kfb`, `tul`, `kuf` | Kfb / Tul are not used (note h). Kuf is the gain on the exciter stabilizing input Vf (0 = off). |

## How to read it

- **The limit in MVAr at a given voltage:** Q_lim = Q'(P / u^k1) · u^k2 × MVA. With a flat table (all q equal),
    Q_lim = q · u^k2 × MVA.
- **The sign convention.** At t = 0, Qref and Vuerr are both negative, and Vuel = 0. If Vuerr starts positive,
    PSLF warns: the unit starts beyond its limit.
- **Compare with the load flow.** The UEL limit and the load flow Qmin should tell the same story. If the UEL is
    more permissive than Qmin, the dynamic model allows more absorption than the steady-state case.
- **xq** is used only for Kadj (SW1 = 1). If xq ≤ 0, it is taken from the generator model.

## PSLF notes

- Output channels: `vuel`, `qref`, `vuer`.
- "Fix bad data" raises Tuv, Tuq, Tup, Tadj, Tu2 and Tu4 to at least 4·Δt.
- The UEL acts only if the exciter's UEL flag is set (esac7c `UEL_flag` = 1–3).

## Checklist

1. Plot the limit curve (P, Q) in MVA and compare it with the generator capability curve and the load flow Qmin.
2. Note k1 / k2 and Vbias: how the limit moves with voltage.
3. Check the initial Vuerr is negative (inside the limit).
4. Check SW1: if 1, confirm xq matches the generator's Lq.
5. Confirm the exciter's UEL flag is on.

## Plant examples

- [Hanford CT Units](../Hanford%20CT%20Units/Hanford_CT_Units.md#uel2c-at-hanford)
