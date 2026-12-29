# L13: Tuning a plant controller to MOD-026 / MOD-027 field data

PSLF, repc_a / repc_d: PVS1, Shallow Basket, Bottleneck (2026-12-16 to 2026-12-29). Details and every table:
`MOD_PSLF\markdowns\MOD_AutoTune_Plan.md`; hand fits: `MOD_tuning_lessons.md`, `MOD_PFR_tuning_lessons.md` there. L10 is the
same job for REEC against PSCAD.

## 1. Symptom

The model starts and ends about right after a Vref / Vreg / Fref step, but its Q or P gets there too fast, too slowly or with
a different shape than the measured response. Or a fit looks good and has values no hardware has.

## 2. Diagnosis

1. **Start point:** does the model start at the measured V, P and Q? If not, fix the case first; no gain fixes it.
2. **Step time:** the model's step and the measured one must line up, or the fit absorbs the shift as lag.
3. **Final value:** with droop it is set by `kc` (voltage) or `ddn` / `dup` (frequency), not by the gains. Without droop
   (`refflg` 1, `vcmpflg` 1) and with the voltage played back, `ki` sets it as well.
4. **Shape:** the slope just after the step tells the cause.

   | Measured slope | Likely cause |
   |---|---|
   | Largest at the step, then falling | PI gains, small lags |
   | A straight line, then a curve in | a rate limit (repc_a: the error limits, rate ≤ `ki · emax`) |
   | Starts near 0 and builds up | lags, or a ramped setpoint |

5. **Units:** a unit at its P limit can't take its share (`Kz`), and the plant falls short whatever the gains.
6. **Inner loops:** a reec Ki / Kp under about 1 /s is likely a data error. Fix it before tuning the PPC around it.

## 3. Root cause

Several parameters slow a response in similar ways, so a fit on shape alone can choose the wrong one. On PVS1 a free fit
reached `tfltr` 10 s and `tfv` 9.4 s; the measured Q was close to a straight ramp, and small error limits explain it with the
filters left as received.

## 4. Fix procedure

1. Run every test of the loop on one SAV and DYD, in the same plant state.
2. Tune the voltage loop on POC Q, UP and DN together. Then run the frequency tests on the tuned DYD and tune them on POC P.
3. Keep the lags inside what hardware can have (`tfltr` to about 0.5 s, `tfv` to about 1 s). A value that ends on its limit is a
   question about the model, not an answer.
4. Turn on rate limits only when the measured slope is straight.
5. Accept a set only when no test gets worse and the final value isn't further off.
6. Run the normal tests again on the tuned DYD.

## 5. Worked example

PVS1, repc_a, Vref UP + DN (RMS in % of the 204.6 MW rating, **Verified** in PSLF):

| Set | `ki` | `kp` | `tfltr` / `tfv` (s) | `emax` / `emin` | RMS UP / DN |
|---|---|---|---|---|---|
| Provided | 0.40 | 0.05 | 0.02 / 0.05 | 1 / −1 | 2.16 / 2.15 |
| Gains and free lags | 0.3006 | 0.6391 | 10 / 9.404 | 1 / −1 | 0.19 / 0.12 |
| Gains and error limits | 0.7436 | 0.01 | 0.02 / 0.05 | 0.002156 / −0.002025 | 0.21 / 0.21 |

Nearly the same fit, but only the last set has lags a plant controller can have.

## 6. Checklist

- [ ] Model starts at the measured V, P, Q; steps line up
- [ ] Final value right, or its cause known (droop, deadband, pinned unit)
- [ ] Slope read before choosing parameters
- [ ] UP and DN fitted together, same plant state
- [ ] No tuned value on a limit without a reason
- [ ] Tests run again on the tuned DYD

## 7. Open questions

- Is PVS1's straight ramp a controller limit or a ramped setpoint? Steps of different sizes would tell: same slope means a
  limit, same duration means a ramped setpoint.
- PSS®E has no plant controller tuner; the method should carry over (**Estimate**).
