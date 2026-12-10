# L01: LVRT lag trip — inverter latched above REEC Vup

Taught 2026-10-19 on Scatter Wash (BESS, REGCA1 + REECC1 + REPCA1, 3-winding MPT 230 / 34.5 / 13.8 kV).

## 1. Symptom

- PRC-029-1 LVRT, **lag** case only: after the 0.01 p.u. dip (12.402–12.722 s) the POC voltage comes back to its
  initial value, but the inverter does not. Its P stays at 0, its Q stays far above its rating, and its terminal
  voltage sits high and flat. 5 s later a voltage relay trips the unit (17.724 s).
- The **lead** case, same dip, recovers to its initial P / Q / V in about a second.
- Clue that something is latched: the values are identical to 4 decimals for 5 s. A recovering plant moves.

## 2. Diagnosis (the reusable part)

1. **Which relay tripped, and on what.** In the step's `log.txt` find "Breaker timer timed out" and the matching
   "Pickup timer started" for the same `VTGTPAT` instance. Read that instance's line in the DYR.
   - Here: instance **3** (`VU 1.15`, `TP 5 s`) picked up at 12.723 s with 1.19 p.u. at the inverter bus and timed out
     at 17.724 s (= 12.723 + 5.0). Instance 1 (1.24 p.u., 0.1 s) never picked up: the voltage peaked at 1.19.
   - Check the timing arithmetic (pickup + TP = trip). It tells you which instance it was without guessing.
2. **The voltage at the time of the trip.** From `results.csv`, the inverter terminal voltage (`g<bus>_<id>_v`) at
   the trip time: here 1.1916 p.u. (pre-fault 1.0401).
3. **Compare with the REEC thresholds.** In the DYR's REEC line: **Vdip** (CON J) and **Vup** (CON J+1). Here
   REECC1 Vdip = 0.9, **Vup = 1.10**. 1.19 > Vup. (If the stuck voltage were low instead, compare with Vdip.)
4. **Compare lead vs lag.** Same dip, but lead comes back to 1.005 p.u. at the terminal (< Vup) and recovers; lag comes
   back to 1.19 (> Vup) and sticks. The difference is which side of Vup the voltage lands on after clearing.
5. **Look inside the models.** `channels.csv` has every REGC / REEC STATE and VAR (since 2026-10-19). Here:

   | t (s) | Vt | Vt_filt (S1) | Iq lag (S5) | Iqcmd (VAR4) | Ipcmd (VAR3) | Pord (S6) |
   |---|---|---|---|---|---|---|
   | 0 | 1.040 | 1.040 | 0.479 | 0.479 | 0.881 | 0.917 |
   | 12.41–12.71 (dip) | 0.24 | 0.24 | 0.479 (frozen) | 1.200 | 0 | 0.917 |
   | 12.725 (cleared) | 1.192 | 0.44 | **2.076** | 1.200 | 0 | 0.917 |
   | 12.8–17.7 | 1.192 | 1.192 | **2.076 (frozen)** | 1.200 | 0 | 0.917 |

   (S = `G999004_1_REECC1_STATE<n>`, VAR = `G999004_1_REECC1_VAR<n>`; run
   `02_WRK_DIR\_runs\20261019_211417_prc_step_full_lag`.)
6. **Read the block diagram** (`05_DOCS\PSSE Dynamic Models\Extracted\REECC1.pdf`, p. 848) for what freezes when:
   `Voltage_dip = 1 if Vt < Vdip or Vt > Vup`; the Q / V PI states and the Iq lag (s4) are frozen while it is 1.
   With **Tiq = 0** the "lag" takes its input (Qext / Vt_filt) at once.

## 3. Root cause

- **Verified (channels):** the Iq lag state jumped to 2.076 at the clearing step and stayed there; Iqcmd stayed at
  its 1.2 limit; with **Q priority** (PQflag = 0) and Imax = 1.2, Ipcmd = 0, so P = 0 although Pord still asked for
  0.917.
- **Reasoned (consistent with the numbers):** 2.076 ≈ 0.498 / 0.24 = the plant's Q order over the *faulted* filtered
  voltage. The state updated for one step at clearing (Tiq = 0), then froze again because the terminal voltage was
  now 1.19 > Vup. 1.2 p.u. of reactive current through the MPT keeps the terminal at 1.19, which keeps Voltage_dip = 1:
  it holds itself. Lead lands below Vup, unfreezes and recovers.
- **Verified (2026-10-20): the trigger.** The one step that updates S5 is the step where the terminal sits between
  Vdip and Vup, here 0.939 at 12.7214 s, part-way up the old profile's 2 ms recovery ramp. With a vertical or 0.1 ms
  recovery edge the same case doesn't latch; the profiles now use 0.1 ms edges. See "Why the IBR Test Tool passed at POC 1.00" below.
- The data side: Vup = 1.10 is only 0.06 above the lag case's 1.04 terminal voltage (the library example uses 1.2),
  and Tiq = 0 lets one step latch a bad value. That is the client's model; worth raising with them.

### Contrast: above Vup but P stays (lead cases)

Asked by the engineer: in `20261019_203518_prc029_ScatterWash_SAV` the lead cases also put the inverter terminal
above 1.1, but P never goes to 0. Ip / Iq below are computed from the unit's P, Q, V on MBASE 187.2 MVA (that run has
no REEC channels).

| Step, time | Inverter V | P (MW) | Iq | Ip | Ipmax = √(1.2² − Iq²) |
|---|---|---|---|---|---|
| HVRT lead, 49.9 s (before) | 0.989 | 171.5 | −0.197 | 0.926 | 1.184 |
| HVRT lead, 50.5 s (POC at 1.2) | **1.150** | 171.5 | −0.454 | 0.797 | 1.111 |
| LVRT lead, 12.725 s (cleared) | **1.200** | 148.2 | +0.817 | 0.659 | 0.879 |
| LVRT lead, 12.8 s | 0.995 | 172.0 | −0.171 | 0.924 | 1.188 |
| LVRT lag, 12.725 s (cleared) | **1.204** | **0** | +1.193 | 0 | ≈ 0 |

- **Being above Vup doesn't cut P.** It sets Voltage_dip = 1, which freezes the Q / V controls and Pord, and adds
  Iqinj. P only falls when the **current limit** takes it: with Q priority, Ipmax = √(Imax² − Iq²). P drops only when
  |Iq| gets close to Imax (1.2).
- **HVRT lead:** the frozen Iq lag held its normal value (−0.197, taken at normal voltage), and Iqinj =
  Kqv × (deadbanded Vref0 − Vt_filt) = 4 × (0.986 − 1.150 + 0.1) ≈ −0.26 adds absorption: Iq = −0.454, matching the
  table (verified arithmetic; it also shows the deadband is subtracted, not just a dead zone). |Iq| 0.45 leaves Ipmax
  1.11, well above the 0.80 needed, so P stays at 171.5. Absorbing Q also pulls the voltage *down*. When the POC goes
  back to 1.0 at 51 s the voltage falls under Vup, the controls unfreeze, and it is back to normal in 0.1 s.
- **LVRT lead:** at clearing Iq is still +0.82 from the dip (P dips to 148), but within 25 ms it swings to absorbing,
  the voltage falls under Vup and it recovers. **Reasoned (not yet seen in channels):** the Iq lag takes the same
  one-step value Q order / faulted voltage as in lag, but the lead Q order is *negative*, so the latched value is
  absorbing. That lowers the voltage, which ends Voltage_dip: **it corrects itself.** In lag the Q order is
  positive, the latched value pushes the voltage up, and that keeps Voltage_dip on: **it holds itself.**
- Rule of thumb: above Vup is only dangerous when the stuck reactive current *raises* the voltage (capacitive)
  and is large enough to use up the current limit.

### Why the latched Q is far above REEC QMax and the REPCA Qmax

Asked by the engineer (2026-10-20): the latched inverter Q is far above REECC1 QMax (0.6) and the REPCA1 Qmax (0.4996).
How does the model allow that?

**Short answer:** those limits apply to the Q **order**, not to the Q the inverter puts out. REGCA / REEC is a current
source: Q out = Iq × Vt, and only the current limit (Imax) caps it.

Channels from `20261020_094701_prc029_ScatterWash_SAV\06_lvrt_lag` (verified; POC 1.0, lag tap 1.05, capacitor in
service; Q in p.u. on MBASE 187.2):

| | 5 s (pre-fault) | 12.5 s (dip) | 12.72 s (cleared) | 13.5 s (latched) |
|---|---|---|---|---|
| Terminal V | 1.035 | 0.245 | 1.200 | 1.204 |
| Vt_filt (S1) | 1.035 | 0.248 | 0.346 | 1.204 |
| Iq lag (S5) | 0.394 | 0.394 (frozen) | **1.696** | 1.696 (frozen) |
| Iqcmd (VAR4) | 0.394 | 1.200 | 1.200 | 1.200 |
| Ipcmd (VAR3) | 0.886 | 0 | 0 | 0 |
| Inverter Q | 0.41 | 0.29 | 1.41 | **1.44 (269 MVAr)** |

The chain:

1. **The limits apply to the order.** REPCA1 Qmax / Qmin limits its output Qext, and REECC1 QMax / QMin limits the
   Q reference. Pre-fault Qext ≈ 0.408, inside both, and the order itself never goes higher.
2. **REEC turns the Q order into a current by dividing by Vt_filt.** With Qflag = 0 and Kqp = Kqi = 0 there is no
   Q feedback inside REEC: Iq = Qext / Vt_filt is simply expected to give Q = Qext. At clearing Vt_filt still holds
   the dip voltage: 0.408 / 0.24 = **1.70 p.u. of current**. No Q limit sits after that division; only the current
   limit does.
3. **The current limit (Imax 1.2, Q priority) clamps Iqcmd to 1.2 and drives Ipcmd to 0.**
4. **The freeze keeps it there.** Vt > Vup, so Voltage_dip = 1 and the Iq lag stays at 1.696. Q out =
   1.2 × 1.204 = **1.44 p.u.**, about 2.4 × QMax and 2.9 × the REPCA Qmax. REPCA can't pull it back: it froze in the
   dip (Vfrz 0.9), and whatever it orders still goes through the frozen lag.

Normally the mismatch lasts milliseconds: Vt_filt catches up (Trv 0.02 s), Iq becomes 0.408 / 1.0 again and Q is back
at the order. The freeze is what turns a one-step error into a steady state.

**Why 1.204 here and not 1.19 as in the 2026-10-19 runs:** REGCA1 has high-voltage reactive current management
(**Volim 1.2, Khv 1**). Above Volim it cuts the reactive current to hold the terminal near 1.2. With the 16 MVAr
capacitor now in service in lag, the voltage would go higher, so REGCA holds it at ≈ 1.204. That is just over relay
**instance 2** (1.20 p.u., 1 s), so this run tripped at **13.723 s** (12.723 + 1.0), not on instance 3 (1.15 p.u., 5 s)
as before. The guard's prediction ignores Volim and gave 1.2047 against 1.2040 measured. **Reasoned:** Volim only trims what
is above 1.2, so it matters only for cases that are already far over Vup.

Lessons:

- Q limits in REEC / REPCA are **not** output limits. To bound what the inverter can deliver, look at Imax (and
  REGCA Volim at high voltage), not QMax / Qmax.
- A Q far above the plant's Q limits in a dynamic run means a latched or saturated current, not a broken limit. Check
  Iqcmd against Imax and Vt_filt against Vt.
- Which relay instance trips can change with small voltage differences (1.19 → instance 3 after 5 s, 1.204 →
  instance 2 after 1 s). Always re-read the trip time.

### Why the IBR Test Tool passed at POC 1.00: the profile's recovery edge (verified 2026-10-20)

Asked by the engineer: the IBR Test Tool's Scatter Wash report (`IBR_Test_Tool\REPORTs\PRC\Scatter Wash 1 - PRC-029-1
Evidence Summary ... _with_plots.docx`, figures 8-7 to 8-9) shows LVRT lag riding through at POC 1.00. After
clearing, the POC Q settles back to ≈ 52 MVAr and P to 170 MW. Why does that tool pass when this one trips?

**Short answer: not the case, the voltage profile.** A latch needs a *trigger*: one solution step where the
inverter terminal lands **between Vdip and Vup** (0.9–1.1). That step lets the Iq lag (S5) track Q order / faulted
Vt_filt (Tiq = 0). The old profile (2 ms ramps, now changed to 0.1 ms, see below) ramped the POC back over 2 ms
(12.720 → 12.722 s), and one 2 ms step landed part-way up the ramp. The IBR Test Tool's 9/3 run used a 1 ms step with
1 ms / 0.1 ms edges (its own code comment; the 9/3 workbooks weren't kept), so no step landed in the window.

What was the same (checked):

- **DYR:** `IBR_Test_Tool\MODELs\_Completed\Scatter Wash 1\ScatterWash_DYR.dyr` is identical to
  `02_WRK_DIR\01_MODELS\ScatterWash_DYR.dyr` (REECC1 Vup 1.10, Tiq 0, same relays).
- **PSS®E:** 36 in both, with the same models (PLBVF1, REGCA1, REECC1, REPCA1, VTGTPAT).
- **Initial condition:** the IBR tool's `ScatterWash_SAV_full_lag.sav` has MPT tap 1.05 and the 16 MVAr capacitor
  in. Both runs start with the inverter at 1.0298 p.u., 171.4 MW, 71.4 MVAr, POC 1.0 and 51.3 MVAr.
- **Latched state:** the guard's load flow on that SAV gives **1.2047** (> Vup). If triggered, it latches.

The test: that SAV run through this tool's LVRT lag step (runs in the session scratchpad, not kept).

| Profile / step size | At 12.7214 s | After clearing |
|---|---|---|
| 2 ms ramp (ours), DELT 2 ms | POC 0.725, inverter **0.939** (in the window) | latched at 1.204, instance 2 trip 13.723 s |
| 2 ms ramp, DELT 1 ms (as the IBR 9/3 run) | in the window | latched, trip 13.723 s |
| **Vertical step** (12.720 → 12.720), DELT 2 ms | POC 1.000, inverter 1.200 | below 1.20 at 12.739 s, below 1.15 at 12.749 s, below Vup at 12.761 s; 1.0297 / 171.6 MW by 13.5 s; **no trip** |

The vertical-step run matches the IBR tool's 9/3 22:26 log
(`IBR_Test_Tool\OUTPUTs\_logs\PRC_20260903_222651.log`) step for step. Its relay timers reset at **12.738 s / 12.748 s**,
and the other edges read the same (0.73 at 1 s, 1.12 at 2.3 s, 0.18 at 12.4 s). The step size isn't the difference.
Both tools also show "Network not converged" for the whole 0.0 p.u. dip (≈ 320 steps).

Why the vertical step recovers: the step never lands in the window, so S5 keeps its frozen **pre-fault** value
(0.394). At clearing the terminal is above Vup (Voltage_dip still on), and Iqinj = Kqv × (Vref0 − Vt + dbd) is
negative. It absorbs Q and pulls the terminal under Vup within ≈ 40 ms. The controls then unfreeze with a normal
order, the same self-correction as the lead cases above.

Where the 2 ms ramp came from: the IBR tool's LVRT workbooks (`IBR_Test_Tool\TESTs\PRC\PRC_029_LVRT_*.xlsx`,
untracked in git) were rewritten **9/4/2026 16:43**. That was after the 9/3 run and after the report with plots was
saved (16:36). This tool's profile CSVs matched the new workbooks row for row (all 8 workbooks checked). The IBR
tool's step size changed with them, and neither change is committed in its git:

| When | IBR Test Tool PRC step | Edges |
|---|---|---|
| Last commit (8/28, `82c030b`) | not set: PSS®E default, half a cycle (≈ 8.3 ms) | — |
| 9/2 20:55 (`PRC0291Runner.py` calls `set_playback_timestep()`) | **1 ms** | 1 ms / 0.1 ms |
| 9/3 22:26: the report run | **1 ms** (log steps 12.4014, 12.4024 …) | 1 ms / 0.1 ms |
| 9/4 16:44 (`DynamicsTools.PLAYBACK_DELT = 0.002`) | **2 ms** | 2 ms, "widened together" |

**Reasoned, not run:** a rerun in the IBR tool today (2 ms / 2 ms) would likely trip too.

#### Ramp and step sweep (verified 2026-10-20)

Our POC 1.00 lag case (`20261020_094701\02_se_lag\full_lag.sav`, tap 1.05, latched-state prediction above Vup) with
the profile edges shortened (all LVRT edges; HVRT's returns at 51 s, 150 s and 1950 s). Runs in the session
scratchpad, not kept.

| Step | Ramp | LVRT lag | HVRT lag (300 s) |
|---|---|---|---|
| 2 ms | 2 ms (old profiles) | **trip** 13.723 s | pass |
| 1 ms | 2 ms | **trip** 13.723 s | — |
| 2 ms | 1 ms | pass | pass |
| 2 ms | 0.1 ms | pass | pass |
| 1 ms | 1 ms (as the report) | pass | pass |
| 1 ms | 0.1 ms (as the report) | pass | pass |

What decides it is **where the one step during recovery lands on the ramp**:

- 2 ms step, 2 ms ramp: lands ≈ 70 % up. POC 0.725, inverter **0.939**: inside the Vdip–Vup window, so it latches.
- 1 ms step, 1 ms ramp: lands ≈ 50 % up (12.7205 s). POC 0.516, inverter **0.738**: below Vdip, so REECC1 stays
  frozen and nothing is triggered.
- 2 ms step, 1 ms ramp: the steps (…7194, …7214 s) miss the ramp (12.720–12.721 s). It passes only because of where
  the steps fall.
- 0.1 ms ramp: no step lands on it at either step size. This one doesn't depend on the step size.

Every passing LVRT lag run spikes briefly to 1.204 at clearing, then is back at 1.0346 p.u., 171.6 MW, 76.3 MVAr
(POC Q 55.8) by 13.5 s. The later 0.25 / 0.5 / 0.7 p.u. dips all ride through. HVRT lag peaks at 1.2005 (2 ms step) /
1.2022 (1 ms) during the 1.20 p.u. hold. After 51.2 s it stays at or under 1.15, ending at 1.134 with P at 171.6 MW.

**Decision (engineer, 2026-10-20): the HVRT / LVRT voltage edges are 0.1 ms** in
`04_GUI_V1\engine\prc\profiles\` (`hvrt.csv`, `lvrt_pv_bess.csv`, `lvrt_wgr.csv`). DELT stays 2 ms. HFRT / LFRT are
unchanged (frequency steps; no latch). Checked through the normal tool path: the POC 1.00 lag case's LVRT lag step no
longer trips. Our profiles now differ from the IBR workbooks (still 2 ms) in those edges only.

Lessons:

- **A pass can hang on one integration step.** When the latched-state prediction is above Vup, whether the unit
  latches depends on whether any single step at clearing lands between Vdip and Vup. That changes with the ramp
  length, DELT and where the steps fall. Treat a pass like that as fragile, not as margin.
- **Make the latched state safe.** The guard's prediction (tap, then lag POC voltage) passes whatever the trigger
  does: the POC 0.9 cure settles at 1.093 even after the jump. The 0.1 ms edges remove the trigger. They don't
  remove the latched state: at POC 1.00 the guard still says "unreachable" (1.2047). Say so in the report.
- **When two tools disagree, compare the inputs.** Check the DYR, the SAV (tap, shunts, unit P/Q), the initial
  condition in the log and the profile edges before suspecting the model.

## 4. Fix procedure

### The engineer's method

Move the inverter terminal voltage so the voltage it lands on after the fault is just inside the REEC band
(under Vup, or over Vdip), using the MPT tap.

1. Read the voltage at the time of the trip and compare it with Vup (or Vdip). The gap is how far to move
   (here 1.19 − 1.10 ≈ 0.09).
2. **Direction:** on a winding tapped on the **HV side** (as here, winding 1 at the 230 kV bus), a **higher ratio
   lowers the LV-side voltage**. (On a winding tapped on the LV side it is the other way round; check which winding
   the case taps.)
3. Make a first tap move, re-run the state estimation, look at the result.
4. If it overshoots, come back by **half** the last move (e.g. 1.00 → 0.95 overshoots → 0.975). Keep halving until
   it is just under the threshold. This is **bisection**: it always converges once the answer is bracketed.

### Refinement: use the relationship (model-based / secant step)

Each try is a full SE + dynamic run, so fewer tries matter. Two lag runs show a near-exact relationship
(**estimate**, fitted on two points, to be checked by the next run):

> post-fault inverter V ≈ V_POC / tap + c,  with c ≈ 0.239 for Scatter Wash (Iq pinned at 1.2 through the
> MPT and collector impedance)
>
> pre-fault inverter V ≈ V_POC / tap + c_pre,  c_pre ≈ 0.088

| Run | V_POC | Tap | V_POC / tap | Inverter V pre | Inverter V post | post − V_POC/tap |
|---|---|---|---|---|---|---|
| `20261019_205040_prc029` (lag, POC 1.0) | 1.0003 | 1.05 | 0.9527 | 1.0401 | 1.1916 | 0.2389 |
| `20261019_210857_prc029` (lag, POC 0.9) | 0.9003 | 0.95 | 0.9477 | 1.0358 | 1.1866 | 0.2389 |

So instead of halving blindly:

1. From the first run, c = V_post − V_POC / tap.
2. Target V* = Vup − margin (e.g. 1.10 − 0.005 = 1.095).
3. Next tap = V_POC / (V* − c), rounded **up** to a tap step (RMIN + n × STEP; here 0.90 + n × 0.00625) and kept
   within RMIN..RMAX.
4. Run it. If still not under, refit c from the new run (or use the last two runs as a secant line in 1 / tap) and
   repeat. If a step overshoots badly, fall back to halving between the last good and bad taps.

Why not plain gradient descent: in one variable with a near-linear response, the best gradient step *is* the
secant/Newton step above. Fixed-rate gradient descent needs a step size tuned by hand and takes more runs. Halving
needs a bracket and about log2(range / step) runs (5 for 32 steps); the model-based step usually needs 1–2.

What this tells you before running anything (**estimates**):

- Post-fault minus pre-fault ≈ c − c_pre ≈ 0.15. So the pre-fault terminal voltage must be about **Vup − margin −
  0.15 ≈ 0.94**, not 1.00, for the post-fault voltage to land under Vup. Getting the terminal to 1.00 is not enough
  here.
- POC 1.0 (default lag): needs tap ≥ 1.0 / (1.095 − 0.239) ≈ 1.17, beyond RMAX 1.10. At 1.10 the post-fault voltage
  is still ≈ 1.15: **the tap alone can't fix this case** (it might just clear instance 3's 1.15, leaving the unit
  latched at P = 0, which is still not a ride-through).
- POC 0.9 (`v_lag` 0.9): needs tap ≥ 0.9003 / 0.856 ≈ 1.052 → **1.05625** (step 25). Post-fault ≈ 1.091,
  pre-fault ≈ 0.94.

### Best: predict the post-fault voltage with a load flow (verified 2026-10-20)

The latched state is a steady operating point, so a load flow reproduces it without a dynamic run:

- At clearing, the Iq lag takes Qext / Vt_filt with Vt_filt still near the dip voltage (0.498 / 0.24 = 2.08), so Iq
  clamps at its limit and Ip = 0. While Vt > Vup it stays there. The grid side is back at its pre-fault voltage.
- So: **post-fault inverter V = the terminal voltage of a load flow with the unit at P = 0 and Iq = Iq max.**
- If that voltage is under Vup − margin, the latch can't hold and the plant recovers (as in the lead case).

How to run it (in memory, never saved):

1. Load the lag SE's case (`full_lag.sav`) with the tap you want to test.
2. Put the unit in **WMOD 1** with PG = 0 and QT = QB = QG = Iq_max × V × MBASE (start V from the case). It must be
   WMOD 1: in WMOD 3 (fixed power factor) PSS®E forces Q = 0 when P = 0, and the answer comes out ~0.24 low (the
   first try made exactly this mistake).
3. Solve with **taps locked** (FNSL option 1 = 0), read V at the inverter bus, recompute Q, repeat until V settles
   (2–3 passes).
4. Compare with **Vup − 0.005**. The engineer set **Vup = 1.10** for Scatter Wash (2026-10-20; the REECC1 value every
   run here used).
5. Too high: raise the tap one real step (RMIN + n × STEP) and repeat. Use the **smallest** tap that passes: each
   step costs POC Q and brings the pre-fault terminal voltage closer to Vdip.

Check against every lag run (Iq max = 1.2, MBASE 187.2):

| Run | Tap | Inverter V pre (run) | Post-fault V (run) | Predicted | Error |
|---|---|---|---|---|---|
| `20261019_203518_prc029` (POC 1.0) | 1.05 | 1.0347 | 1.2040 | 1.2047 | +0.0007 |
| `20261019_205040_prc029` (POC 1.0) | 1.05 | 1.0401 | 1.1916 | 1.1916 | 0.0000 |
| `20261019_210857_prc029` (POC 0.9) | 0.95 | 1.0355 | 1.1866 | 1.1866 | 0.0000 |
| `20261019_214412_..._tap105625` (POC 0.9) | 1.05625 | 0.9448 | 1.0913 (recovered) | 1.0912 | −0.0001 |

- The predicted Q matches the run's latched Q too (e.g. 267.7 MVAr both).
- It works whether the run latched or recovered, because the clearing instant is the same either way.
- The fitted constant c ≈ 0.239 above was this load flow in disguise. The load flow needs no fit and carries to other
  plants (their own Iq max, MBASE, impedances).
- POC 1.0 at tap 1.10 (RMAX): predicted **1.161**, still over 1.10. Confirms the tap alone can't fix that case.
- Caution when re-checking old runs: read the tap from the SE log / `meta.json` (`mpt_taps`), not from the saved
  case. `20261019_203518\02_se_lag\full_lag.sav` was edited to tap 1.10 after the run (2026-10-20 08:48); the run
  used 1.05.

Scripts: session scratchpad `fulltap\predict.py`, `fulltap\p203.py` (temporary).

**Built into the lag SE (2026-10-20): the LVRT lag tap guard** (`04_GUI_V1\engine\lag_tap_guard.py`). After a full-lag
SE with a DYR (always in PRC), it runs this prediction, finds the smallest tap step that passes, and re-runs the SE
with that tap held so the POC targets are matched again. Imax is used as the latched Iq for every model (an upper
bound: VDL1, Kqv or P priority can only lower it). First result, Scatter Wash POC 0.9, WMOD 1, capacitor in (verified):

| | Tap | Inverter V pre | Predicted post | POC Q |
|---|---|---|---|---|
| SE alone | 0.95 | 1.030 | 1.1997 | 55.9 |
| With the guard | **1.06875** (one step more than the hand fix: the 16 MVAr capacitor now in service lifts the plant side) | 0.941 | 1.0931 | **55.8** (re-matched) |

LVRT lag step on that case: post-fault peak **1.0931** (as predicted), P back to 171.6 MW in 0.3 s, no trip to 100 s,
POC Q held at 55.9. POC 1.0: the guard reports "unreachable" (1.161 at RMAX) and leaves the SE result alone.

### The cure when the tap can't reach: lower the lag case's POC voltage (engineer, 2026-10-20, verified)

When the guard says "unreachable" (POC 1.0 here: 1.161 even at RMAX 1.10), the next lever is the **voltage the lag
case is built at**, not the dynamic model. The post-fault voltage scales with it (≈ V_POC / tap + 0.24), so a lower
POC voltage brings the reachable tap back into range.

- How: PRC form, **Lag case V** (p.u. at the MPT HV bus). The engineer used **0.9** (and **Lead case V 1.1**).
- The guard then does the rest: it found tap 1.06875 and re-ran the SE with it held.
- Order of levers, as taught: (1) MPT tap (the guard does it); (2) if the tap can't reach, the lag case's POC
  voltage; (3) only then raise the model with the client. Never change the dynamic model to make a case pass.
- Rough limit for Scatter Wash with the capacitor in (guard sweep, estimate): about 0.93 p.u. or lower; 0.9 verified.

Run `20261020_102126_prc029_ScatterWash_SAV` (Lead V 1.1, Lag V 0.9, WMOD 1, capacitors per rule, guard on), all
steps finished, **no relay trip in any step**:

| Step | Pre-fault: POC V / Q, inverter V | Inverter after the event | End |
|---|---|---|---|
| 02 SE lag | guard: 1.1997 predicted at tap 0.95 → tap **1.06875**, predicted 1.0931 | | SE re-converged, POC Q 56 MVAr |
| 06 LVRT lag | 0.900 / 56.1 MVAr, 0.941 | peak **1.0931** at clearing (as predicted), P back to 171.6 MW by 13.0 s | P 171.6, V 0.941 at 100 s |
| 05 LVRT lead | 1.100 / −55.9 MVAr, 0.995 | 1.20 spikes of a few ms (12.72 s, later dips), recovers each time | P 171.5 at 100 s |
| 04 HVRT lag | 0.900 / 56.0 MVAr, 0.941 | 1.2005 for 24 ms at 50.0 s, recovers | P 171.5 at 300 s |
| 03 HVRT lead | 1.100 / −55.9 MVAr, 0.995 | max 1.093 | P 171.5 at 300 s |

- The spikes above 1.20 last milliseconds, far below the relays' 1 s / 5 s timers. Watch them on a plant with faster
  relay settings.
- The lead SE still warns that −55.9 MVAr is past the units' QB + 5 % (−38.4 MVAr). That is separate from this lesson.

### Practical points

- **Holding the tap once set.** The tool solves every case with taps locked (FNSL option 1 = 0 in the SE, the PRC
  base read and the dynamic run's load), so a tap set in the SE stays put in the tool; the case's VMIN / VMAX are
  never consulted (lesson [L02](L02_MPT_Tap_Auto_Adjust.md)). Only a solve with tap adjustment on, e.g. opening the
  case in PSS®E and solving with "lock taps" off, could move it back.

- **The SE re-taps.** In full lag / lead, the SE moves the MPT tap itself to hold the MPT LV bus at 0.99–1.01 p.u.
  Re-running the SE puts the tap back. To try a tap by hand without changing code: open the step's `full_lag.sav` in
  PSS®E, set the tap, solve (taps locked), save it under a new name, and run only the LVRT step on it (copy the
  step's `config.json`, point `sav` at the new case, `run_worker.py <config>`). Check that the POC Q is still at the
  full-lag target after the re-solve.
- After a tap change also check the pre-fault side: terminal voltage above Vdip and the low-voltage relays
  (here 0.85 p.u. for 20 s), units within QT / QB.
- Once the post-fault voltage is under Vup the latch should release and the plant recover, so the trace will no longer
  be flat. The test is "no relay trip and P recovers", not a particular voltage.

### Prevention: set the lag tap right the first time (under discussion, nothing built)

The engineer's proposal: when the SE sets the lag tap, check the inverter terminal and keep it at or below 0.93.
Discussion so far:

- **Why a fixed number is risky.** The post-fault jump is (Iq latched − Iq pre-fault) × X, where X is the
  terminal-to-POC reactance (≈ 0.21 p.u. on MBASE here). Measured jumps: 0.151, 0.151, 0.146 (the third run had a
  higher Iq before the fault). The jump depends on the plant's impedance and Iq, and the threshold on its REEC Vup (often
  1.2, where the latch may not happen at all). 0.93 is also only 0.03 above Vdip (0.9), and lower voltage costs Q
  capability (Q ≈ V × I).
- **Per-plant band instead** (from the SAV + DYR, no dynamic run):
  - ceiling: V_pre ≤ Vup − 0.005 − (Imax − Iq_pre) × X. Scatter Wash: 1.10 − 0.005 − 0.72 × 0.21 ≈ **0.944**
    (verified: 0.945 at tap 1.05625 rode through with 1.091 post-fault).
  - floor: V_pre ≥ Vdip + margin and above the undervoltage relay settings (here 0.85 / 20 s).
  - X from a power-flow sensitivity: nudge the unit's Q, read ΔV at its terminal.
  - The SE's lag tap goal would become "inverter terminal in the band" instead of "MPT LV bus at 1.0".
- **Screening run as the safety net:** right after the lag SE, a short dynamic run with one deep dip (~10 s). Check
  post-fault V < Vup and P recovers; if not, one secant tap step and screen again. It catches what the formula misses
  (e.g. REECA1's Thld / Iqfrz).
- **Lead mirror:** check the lead post-fault voltage against Vdip the same way (an absorbing latch that pulls the
  terminal under Vdip would hold itself low).
- **Pre-run warning:** Vup within ~0.15 of the lag terminal voltage, or Tiq = 0, flagged before the run (and worth
  raising with the client).
- **POC Q trade-off:** a tap set inside the SE lets the SE re-match POC Q, but the unit may not have the Q at that tap
  (here ~104 MVAr needed vs 98.5 with the 5 % allowance). Then it is full lag at the POC vs a safe terminal voltage:
  the engineer's call per study.

## 5. Worked example (Scatter Wash, 2026-10-19)

| Run | What | Result |
|---|---|---|
| `20261019_205040_prc029_ScatterWash_SAV` | LVRT lead + lag, POC 1.0; lag tap 1.05 | lead recovers; lag latched at 1.19, instance 3 trip 17.724 s |
| `20261019_211417_prc_step_full_lag` | lag step re-run with REGC / REEC channels | same trip; channels in section 2 (folder since deleted) |
| `20261019_210857_prc029_ScatterWash_SAV` | `v_lag` 0.9: POC 0.9; lag tap 0.95 | lag latched at 1.187, instance 3 trip 17.724 s |
| `20261020_094701_prc029_ScatterWash_SAV` | POC 1.0, WMOD 1, capacitor in, guard on; lag tap 1.05 | guard "unreachable" (1.161 at RMAX); latched at 1.204 (REGCA Volim), instance 2 trip 13.723 s |
| `20261020_102126_prc029_ScatterWash_SAV` | **Lag V 0.9**, Lead V 1.1, guard on; lag tap 1.06875 | **cured:** lag post-fault 1.0931, P recovers, no trip in any step |
| IBR Test Tool, 9/3/2026 22:26 (report figures 8-7 to 8-9) | POC 1.0, lag tap 1.05, 1 ms step, 1 ms / 0.1 ms edges | rides through (no step in the Vdip–Vup window) |
| Scratchpad, 2026-10-20 | IBR tool's `full_lag.sav` in this tool: 2 ms ramp / 2 ms ramp at 1 ms DELT / vertical step | trip 13.723 s / trip 13.723 s / **no trip** |
| Scratchpad, 2026-10-20 | `094701` POC 1.0 lag case, ramp × step sweep (section 3) | 2 ms ramps trip; 1 ms and 0.1 ms ramps pass at 1 ms and 2 ms steps |
| Scratchpad, 2026-10-20 | Same case, shipped 0.1 ms profiles, normal tool path | **no trip** |

**Goal set by the engineer (POC 0.9 case): post-fault inverter terminal from 1.1866 to 1.095** (Vup 1.10 − 0.005).

| Tap | Step n (0.90 + n × 0.00625) | Post-fault inverter V |
|---|---|---|
| 0.95 | 8 | 1.1866 (measured, `20261019_210857`) |
| 1.05 | 24 | ≈ 1.0963 (estimate): just misses 1.095 |
| 1.05625 | 25 | ≈ 1.0913 (estimate) → **1.0913 measured** |

**Result at tap 1.05625** (verified, run `20261019_214412_prc_step_full_lag_tap105625`): the SE's `full_lag.sav` from
`20261019_210857` with winding 1 set to 1.05625 and re-solved with taps locked (case in the session scratchpad), then
only the LVRT lag step run on it.

| t (s) | POC V | Inverter V | Inverter P | Inverter Q | Iq lag (S5) | Iqcmd | Ipcmd |
|---|---|---|---|---|---|---|---|
| 0 | 0.900 | 0.945 | 171.7 | 93.8 | 0.530 | 0.530 | 0.970 |
| 12.5 (dip) | 0.010 | 0.243 | 0.5 | 54.4 | 0.529 (frozen) | 1.200 | 0 |
| 12.725 (cleared) | 0.900 | **1.091** | 0 | 245.1 | 1.201 | 1.200 | 0 |
| 12.749 | 0.900 | 1.053 | 17.7 | 198.0 | 0.568 | 0.580 | 1.042 |
| 13.0 → 100 | 0.900 | 0.945 | 171.6 | 93.3 | 0.527 | 0.527 | 0.970 |

- Same jump at clearing (S5 to Q order / faulted voltage), but the terminal lands at 1.091 < Vup, so Voltage_dip
  clears, S5 tracks again and P is back to 171.6 MW within 0.3 s. **No relay trip** to 100 s; the later dips (0.25,
  0.5, 0.7 p.u.) ride through and every pickup timer resets.
- The fit held: c = 1.0913 − 0.9003 / 1.05625 = 0.2389, the same as the two earlier runs. Pre-fault terminal 0.945
  (estimate 0.94).
- **Side effect:** with the tap moved after the SE, the POC Q is 48.3 MVAr, not the full-lag target 55.9 (the unit
  is already at its QT, 93.8 MVAr, so the extra MPT reactive loss comes out of the POC). The case is no longer exactly
  full lag; see open question 6.

Lag POC voltage the tap can handle (guard, capacitor in, 2026-10-20; predicted post-fault V at RMAX): 0.97 → 1.133,
0.96 → 1.124, 0.95 → 1.115, 0.94 → 1.106. **Estimate:** about 0.93 p.u. or lower passes; 0.93 / 0.92 not run yet.

POC 1.0 case at tap 1.10: not run dynamically; the load-flow predictor gives 1.161 (> Vup), so the tap can't reach
it.

## 6. Checklist

- [ ] Trip: which relay instance (pickup time + TP = trip time), its setting, the voltage at the trip.
- [ ] Is the unit latched (flat values, P = 0, Iqcmd / Ipcmd at a limit)? Compare with the case that recovered.
- [ ] REEC Vdip / Vup vs the stuck voltage; PQflag (Q or P priority); Imax; Tiq.
- [ ] REEC / REGC channels around clearing: which state jumped and froze.
- [ ] At clearing, did any step put the terminal between Vdip and Vup (the trigger)? Check the profile's edges (ramp
      or vertical) and DELT, and say so if a pass depends on it.
- [ ] Another tool disagrees? Compare DYR, SAV (tap, shunts, unit P/Q), the logged initial condition and the
      profile edges first.
- [ ] Guard says "unreachable"? Lower **Lag case V** (0.9 cured Scatter Wash) and re-run; don't touch the DYR.
- [ ] Q far above the REEC / REPCA Q limits? Those cap the order only; compare Iqcmd with Imax and Vt_filt with Vt.
- [ ] Which MPT winding is tapped (direction of the tap effect); RMIN / RMAX / STEP.
- [ ] Predict V_post with the latched-state load flow (WMOD 1, P = 0, Iq = Iq max, taps locked); pick the smallest
      tap step with V_post ≤ Vup − 0.005; check it is within range.
- [ ] After the change: no trip, P recovers, pre-fault voltages and relays OK, POC Q still on target.

## 7. Open questions

1. You said the new full_lag went from 1.04 to 1.01 p.u. at the terminals. In `20261019_210857` the inverter terminal
   is 1.036 (from 1.040) and the 34.5 kV MPT bus is 1.001. Was 1.01 a different case you made in PSS®E, or the MV bus?
2. ~~Margin under Vup~~ Answered: the target is Vup − 0.005 (here 1.095).
3. Is lowering the pre-fault terminal voltage to ≈ 0.94 acceptable for the study, or is there a lower limit you hold
   (e.g. 0.95, or the plant's real operating range)?
4. ~~When the tap can't reach, what is the next lever?~~ Answered (2026-10-20): the lag case's POC voltage (Lag case
   V 0.9 cured Scatter Wash, run `20261020_102126`). The dynamic model is not changed.
6. With the tap moved, the POC Q drops from 55.9 to 48.3 MVAr (unit already at QT). Is that acceptable for the lag
   case, or must the POC stay at full lag (then the tap has to be fixed during the SE, and the SE can't reach 55.9
   at this tap without more unit Q)?
7. ~~Should the tool learn this?~~ Answered: yes, built as the LVRT lag tap guard (2026-10-20, see section 4).
8. ~~Recovery edges: 2 ms ramps or sharp steps?~~ Answered (2026-10-20): 0.1 ms HVRT / LVRT voltage edges in
   `engine\prc\profiles\`, DELT 2 ms (sweep in section 3). This removes the trigger, not the latched state above Vup.
   The IBR Test Tool is not changed from this project; its workbooks keep their 2 ms edges.
