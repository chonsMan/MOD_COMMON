# L08: State Estimation full lag fails, LTC MPT hunts between two taps

**Simulator:** PSLF (PSLF Test Runner, `04_GUI_V3`). **Plant:** Little Bear (`Little_Bear_1.sav`), one 48.51 MVA
inverter unit, 40 MW. **Taught:** 2026-11-09. **Run:** `02_WRK_DIR\_runs\20261109_134450_prc029_Little_Bear_1`.

## 1. Symptom

The PRC-029 suite's `02_se_lag` step (full lag, POC pf 0.95) failed, so `04_hvrt_lag` and `06_lvrt_lag` were skipped
("no full lag case"). Full lead (`01_se_lead`) converged in 3 iterations on the same case.

```
Iter  1 | P err:  0.0000 | Q err: -25.5428 | V err:  0.000000
RuntimeError: Power flow did not solve (iteration 2): the case has no solution at this operating point ...
PSLF: WARNING: SOLUTION stopped due to maximum number of iterations
      Stopped after 21 iterations   Estimated solution error 0.0082 MW, 0.0612 MVAR   At buses 1006 LBA_HV1
```

The error text suggests the operating point doesn't exist. It does: see §2 step 4.

## 2. Diagnosis

1. **Were the capacitors the problem?** No. The SE puts every capacitor in for full lag and takes them out for full
   lead (only the status changes). The log says "Full lag: SVD capacitor 1003 [v] 2.0 MVAr in service". The 2 MVAr
   comes from the SVD's capacitive steps (`Bstep × Nstep`), and the SVD's B / Bmin / Bmax are 0.
2. **How big was the jump?** The pf target is Q0 = +|P0| × tan(acos 0.95) = +13.15 MVAr at the POM. The case starts at
   −12.40 MVAr, so the error was −25.5 MVAr. The loop puts `q_error × Mbase / facility MVA` on each unit. With one
   unit, all 25.5 MVAr went onto it at once: Qgen −4.5 → +21.0 MVAr (Qmax 25.2).
3. **What did the power flow do?** The case was replayed in a scratch PSLF: capacitor in, CM 1, Qgen + 25.54, then
   `solve_case()` (tap adjustment on, the default). The mismatch **alternated** between ~0.11 and ~0.001 for every
   iteration until the limit, which is a control toggling between two states. The LTC MPT 1004-1003-1005 (Type 2,
   regulates the collector bus 1003 in 0.98..1.02, step 0.00625) had moved 1.0125 → 1.06875 (9 steps) to pull 1003
   down from the unit's extra Q. It then sat at the band edge (1003 ≈ 1.018).
4. **Is the operating point solvable?** Yes:
   - **Same jump, taps fixed** (`solve_case(0, psp)` with `psp.tap_adjustment = 0`): solved at once, POM Q 13.10
     MVAr.
   - **Smaller jumps, taps free** (+12 and +6 MVAr): both solved.
   - So it is the size of the step, not the target.

## 3. Root cause

One large Q correction in a single SE iteration moved the collector voltage so far that PSLF's LTC adjustment had to
travel many taps within one power flow, and it ended up hunting between two taps at the edge of its band. The power
flow hit its iteration limit with a small mismatch left. The SE treats any failed solve as "no solution", so it stopped.

Full lead didn't fail because there the case was already near the target (0.75 MVAr error).

## 4. Fix procedure

Ramp the Q correction instead of applying it in one step. **Verified** (`engine\state_estimation.py`, `Q_STEP = 0.10`):
for full lag / lead on the POC pf basis, each iteration's correction is capped at 10 % of the facility MVA, and the
LTC follows a few taps at a time. A plain Q0 target is unchanged, so the GUI SE stays in step with
`03_COMMON_SCRIPTS\StateEstimation_v3.py`. (The inverter-basis full lag / lead already ramped over `Q_RAMP` iterations.)

The other option was to retry a failed solve with taps fixed, then free them for a last solve. It wasn't chosen: the
ramp lets PSLF keep moving the LTC the normal way.

## 5. Worked example

| | Before | After (Q_STEP 0.10 → 4.85 MVAr per iteration) |
|---|---|---|
| Full lag | power flow failed at iteration 2 | converged in 8 iterations, POM Q 13.05 MVAr (target 13.15, tol 0.1) |
| Full lead | 3 iterations, −13.14 MVAr | 3 iterations, −13.14 MVAr |

Lag Q error by iteration: −25.4, −20.1, −15.2, −10.5, −6.1, −1.7, −0.3, −0.02. At the end the LTC is at 1.06875,
1003 at 1.0177 p.u. and the unit terminal 1001 at about 1.06 p.u. (behind the fixed-tap GSU; worth a look for the lag
case).

Case data: unit 1001 Qmax/Qmin ±25.2 MVAr, Mbase 48.51. GSU 1001-1002 Type 1. MPT 1004-1003-1005 Type 2, Kreg 1003,
Vtmin/Vtmax 0.98/1.02, Tmin/Tmax 0.9/1.1, Stepp −0.00625. POM 1004 → 1006, V0 1.0348 p.u. (119.0 kV).

## 6. Checklist

- SE fails at iteration 2 after a big first Q error: look at PSLF's iteration lines in `term.log`. A mismatch that
  **alternates** between two values means a control is toggling (LTC tap, switched shunt), not a case with no solution.
- Check the LTC: Type 2, `Kreg`, `Vtmin..Vtmax`, `Tapp` before and after. A tap that ran several steps and sits at the
  band edge is the sign.
- Prove the point exists: the same step with `tap_adjustment = 0`, and smaller steps with taps free.
- One-unit plants feel this most: the whole error goes on one machine.
- A capacitor's MVAr may sit in the SVD steps (`Bstep`/`Nstep`) with B / Bmin / Bmax = 0.

## 7. Open questions

- Is 10 % of facility MVA per iteration enough on a plant with a narrower LTC band or a bigger tap step? Raise
  `n_iter` before making the step smaller.
- Does PSS®E's SE meet the same hunting on its LTC auto-adjust (L02)? Not checked.
