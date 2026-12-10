# L09: Bump test Q settles off its pre-fault value (REPCA1 deadband and grid strength)

**Simulator:** PSS®E 36.6 (PSS®E Test Runner, `04_GUI_V1`). **Plant:** Swift Air Solar (REGCA1 + REECA1 + REPCA1,
158.4 MVA, MFO 145 MW). **Taught:** 2026-11-13. **Builds on:** [Bump_Test_Q_Offset_REPCA1.pdf](Bump_Test_Q_Offset_REPCA1.pdf)
(2026-10-23, same plant: why the offset forms). **Runs:** `02_WRK_DIR\_runs\20261112_104800_bump_test_20260720_Swift_Air_SAV`
and `02_WRK_DIR\_runs\20261113_swift_air_SC2768_compare\` (in `MOD_PSSE`).

## 1. Symptom

Bump test (3-phase fault at the POC, 5.0–5.1 s): after the fault, inverter Q and the inverter terminal voltage don't
return to their pre-fault values. Inverter Q 7.28 → 7.82 MVAr (+0.54), POC Q −24.26 → −23.68 MVAr, inverter V
1.0016 → 1.0025 p.u. POC voltage is back at 1.0288 exactly. Q goes flat (7.8244 MVAr from ~15 s to the end).

The DYR's own header says the client already tried to fix this by raising REPCA1 Kp. That can't work (§3).

## 2. Diagnosis

1. **Which quantity is really off?** Table pre-fault (4.9 s) vs end of run for POC V / Q and unit V / Q. Here only Q
   is off; the unit voltage is off *because* Q is (more Q through the GSU / collector raises the terminal).
2. **What does the grid look like?** Read the SAV: slack GENCLS at bus 9999, MBASE 999, ZSORCE j0.0001, tied to the
   POI by a j0.0001 branch. An infinite bus: the plant can't move the POC voltage at all, so the plant controller's
   only feedback is its droop term Kc·Q.
3. **Rebuild the controller's error from `results.csv`.** REPCA1 with VCFlag 0 (droop), RefFlag 1:
   error = Vref − (V_POC + Kc · Q_branch / MVA_ppc), with Vref = `meta.json` `ppc.vref0`, Q_branch = POC Q (MVAr),
   MVA_ppc = `ppc.mva`. **Verified**: the error is exactly 0.00000 pre-fault, so the inputs are right.
4. **Compare it with the deadband.** After clearing, |error| > dbd (0.00362) only from 5.10 to 5.15 s; from then on it
   is ≈ −0.00006 p.u., 60× inside. Inside the deadband the PI integrator gets no input, so it holds whatever it
   picked up during the recovery. That is the flat Q.
5. **How wide is the window?** Q can rest anywhere within ±dbd / (Kc + X_grid) (on the PPC base; X_grid = 0 for an
   infinite bus). Swift Air on the infinite bus: ±0.00362 / 0.0144 = ±0.25 p.u. ≈ ±40 MVAr. Same form as L05's
   ΔQ = (ΔV − dbd)/(Kc + X_src).
6. **Test it, on copies.** Set the real grid strength on the slack (§4) and run once with the deadband as delivered and
   once with dbd1 = dbd2 = 0.

## 3. Root cause

Two parts (the PDF has the detail of the first):

- **Forms:** REPCA1's Tfltr (0.04 s) keeps the measured error large for ~0.2 s after clearing, while the integrator is
  no longer frozen (V > Vfrz 0.88), so it integrates extra Q.
- **Stays:** afterwards the error sits inside the ±0.00362 deadband, so nothing drives the integrator back.

Once the offset is held, no gain moves it: the gains multiply the deadband's output, and that output is 0. But Kp and
Ki set **how much** is picked up (§6c): offset ≈ Ki × the error integrated while the PI is out of saturation, so a
bigger Kp (shorter window) or a smaller Ki shrinks it. Neither makes it zero.

Grid strength decides how bad it looks. On an infinite bus the window is ±40 MVAr and, with the deadband removed, the
only restoring force is Kc, so the offset decays with τ = (1 + Kp·K)/(Ki·K), K = Kc = 0.0144 → **58 s** (PDF run B,
verified). A real grid impedance adds to K, which narrows the window and speeds the unwind.

## 4. Fix procedure

1. **Model the grid at its real strength first.** From the TO's short-circuit MVA and X/R at the POI, with the slack's
   ZSORCE on its own MBASE (L05 §9):
   |Z| = MBASE / SC_MVA, R = |Z| / √(1 + (X/R)²), X = (X/R) · R.
   Or put the same impedance on the slack–POI branch on SBASE (|Z| = SBASE / SC_MVA) with ZSORCE stiff, which is the
   app's "SCR at = Line off MPT HV" form. One place, not both. Check what else sits between slack and POI first.
2. **If Q still settles off, it is the deadband.** Confirm with dbd1 = dbd2 = 0 on a copy of the DYR.
3. **Don't "fix" it in the model by yourself.** If the ±dbd is the real field setting, the offset is true plant
   behaviour (it can land anywhere in the window). Report it with the window size; changing dbd is the client's call.

## 5. Worked example

Swift Air, SC_MVA 2768 at X/R 6 (SCR ≈ 19 on MFO 145): ZSORCE = 0.05933 + j0.35600 on 999 MVA
(or 0.005939 + j0.035636 on 100 MVA on the 100–9999 branch). Runs in `20261113_swift_air_SC2768_compare\`
(`inputs\` = SAV copy with that ZSORCE, DYR copy with dbd 0, configs; `compare_poc_v_q.png` = overlay).

Inverter Q minus pre-fault (MVAr), **verified**:

| Run | 6 s | 7 s | 8 s | 10 s | 20 s | 50 s |
|---|---|---|---|---|---|---|
| Infinite bus, dbd ±0.00362 (original) | +3.60 | +0.88 | +0.58 | +0.54 | +0.54 | +0.54 |
| A: SC 2768, dbd ±0.00362 | +2.98 | +0.64 | +0.38 | +0.35 | +0.35 | +0.35 |
| B: SC 2768, dbd 0 | +1.40 | +0.08 | +0.04 | +0.04 | +0.03 | +0.006 |

- A: the real grid narrows the window to ±dbd / (Kc + X_grid) = 0.00362 / (0.0144 + 0.0564) ≈ ±0.051 p.u. ≈ **±8 MVAr**
  (**estimate**; X_grid 0.0356 on 100 MVA = 0.0564 on 158.4). The 0.35 MVAr offset is well inside it: held.
- B: Q back within 0.1 MVAr by 6.6 s; inverter V back to 1.0016. The small tail decays with τ ≈ 20 s (measured from
  10 → 50 s); the formula with K = Kc + X_grid = 0.0708 gives 15.6 s (**estimate**, the right order).
- POC voltage now sags and overshoots realistically (post-fault max 1.087 vs 1.030 on the infinite bus).

## 6. Checklist

- Q (or unit V) settles off pre-fault and goes **flat**: suspect an integrator held by a deadband.
- Rebuild error = Vref − (V + Kc·Q/MVA) from `results.csv`; it must be 0 pre-fault. Compare with dbd after clearing.
- Window = ±dbd / (Kc + X_grid) on the PPC base. Offset inside it = held, by design.
- Check the slack: an infinite bus (tiny ZSORCE) makes the window as wide as it gets and the unwind as slow as it gets.
  Use the TO's SC_MVA and X/R.
- Kp up / Ki down make the offset smaller (§6c) but never zero, and they change the MOD-026 response; dbd = 0 on a
  DYR copy is the test that it is the deadband.
- Never edit `01_MODELS`: put case / DYR copies in the comparison run folder and point the configs at them (absolute
  paths work).

## 6a. What else moves the offset (REEC sweep, 2026-11-13)

The engineer asked whether anything besides the deadband is involved. One parameter at a time on DYR copies, SC 2768
case, REPCA1 deadband as delivered, 30 s runs. Folder: `02_WRK_DIR\_runs\20261113_swift_air_reec_experiments\`
(`summary.csv`, one subfolder per variant). Inverter Q minus pre-fault at 30 s, **verified**:

| Variant | ΔQ (MVAr) | Note |
|---|---|---|
| As delivered | +0.35 | |
| REPCA1 dbd 0 | +0.02 | still unwinding (τ ≈ 20 s) |
| REECA1 Tiq 0.02 / 0.2 / 1 / 2 s (0.46) | +0.29 / +0.22 / +0.45 / +0.47 | not monotonic |
| REECA1 Kqv 0 (2) | +0.37 | removes the 1.30 p.u. clearing spike (Vt max 1.03): REEC's own Iqinj while Vt_filt still reads low |
| REECA1 Kqv 5 | +0.37 | |
| REECA1 Trv 0.1 (0.01) | +0.25 | |
| REECA1 no dip logic (Vdip 0, Vup 9) | **−1.01** | sign flips: without the dip freeze Tiq runs through the fault |
| REECA1 Thld −0.5 | +0.35 | |
| REECA1 Thld +0.5 (Iqfrz 1.0) | unit lost at ~5.35 s | holds full capacitive Iq 0.5 s → Vt 1.30 → (likely) VTGTPAT HV trip |
| REECA1 QFLAG 1 (local Q / V PI) | +0.39 | |
| REECA1 PQFLAG 1 | +0.38 | |
| REECA1 Imax 1.3 (1.0) | +0.38 | |
| REGCA1 Iqrmax / Iqrmin ±999 (±20) | +0.35 | |
| REPCA1 Vfrz 0 / 0.99 (0.88) | +0.35 / +0.35 | no effect at all (see §7) |
| REPCA1 Tfltr 0.001 (0.04) | −0.31 | |

**Conclusion:** nothing in REEC (or REGC) *causes* a held offset. Everything that shapes Q or V in the ~0.2 s after
clearing changes **where** REPCA1's integrator lands, and the deadband then **holds** it there. The landing point
can even change sign (−1.0 to +0.5 MVAr here). Only removing the deadband makes Q return. So a bump test Q offset
inside ±dbd/(Kc + X_grid) is a deadband result, not a REEC tuning problem: don't tune REEC to hit pre-fault Q.

## 6b. Where the offset is picked up (REPCA1 states, 2026-11-13)

The PSS®E app records the plant controller's STATEs since 2026-11-13 (`REPCA1_STATE1..7` in `channels.csv`; STATE3 =
s2, the Q PI integrator). Re-run of the SC 2768 base case
(`20261113_swift_air_reec_experiments\with_repca_states\`), **verified**:

| t (s) | POC V raw | s0 (filtered V) | dbd output (VAR8) | s2 (PI integrator) |
|---|---|---|---|---|
| 4.90 | 1.029 | 1.0266 | 0 | 0.04597 |
| 5.10 (fault on) | 0.000 | 0.085 | 0.938 | 0.04597 |
| 5.15 | 1.039 | 0.779 | 0.245 | 0.04597 |
| 5.20 | 1.035 | 0.961 | 0.063 | 0.04597 |
| 5.30 | 1.034 | 1.027 | 0 | 0.04855 |
| 10–30 | 1.029 | 1.027 | 0 | 0.04818 (held) |

- The integrator does **not** move during the fault or for ~0.1 s after clearing, in all of base, Vfrz 0 and Vfrz
  0.99: Kp × error (6.1 × up to 0.94) ≫ Qmax − s2, so the PI output sits on Qmax (0.506) and the non-windup limit
  holds s2. Vfrz never gets to matter here.
- s2 only integrates in the tail where 0 < Kp × error < Qmax − s2 (error < ≈ 0.075, from ~5.19 s) until the
  **filtered** error enters the deadband (~5.3 s). ΔS2 = 0.04818 − 0.04597 = 0.00221 p.u. × 158.4 MVA = **0.35 MVAr**:
  the whole held offset.
- Correction to §2 step 4: the controller acts on s0 (Tfltr 0.04 s), which is back at ~1.027 only by 5.3 s. The raw
  POC voltage left the deadband at 5.15 s; the filtered one did not.

## 6c. REPCA1 gains and deadband size (2026-11-13)

Same harness, SC 2768 case (`20261113_swift_air_reec_experiments\repca_gains\`). Held inverter Q offset at 30 s,
**verified**:

| REPCA1 change (delivered) | ΔQ (MVAr) |
|---|---|
| As delivered (Kp 6.1, Ki 1.3, Kc 0.0144, dbd ±0.00362) | +0.35 |
| Kp 3 / 12 | +0.93 / +0.12 |
| Ki 0.65 / 2.6 | +0.18 / +0.70 (∝ Ki) |
| Kc 0.05 | +0.27 |
| dbd ±0.00181 (half) | +0.25 |
| dbd 0 | +0.02 at 30 s, decaying |

The window theory (§6b) predicts both trends: the PI leaves saturation when Kp × error < Qmax − s2, so a bigger Kp
starts the integrating window later (smaller error left to integrate), and s2 picks up Ki × ∫error. The deadband's
size barely matters: half the deadband still holds 70 % of the offset. Order of options for a client: accept it (if
dbd is the field setting) → dbd 0 / the field value → Kp up or Ki down (both change the MOD-026 response, check
against field data) → anything else just moves it.

## 7. Open questions

- ~~Why do REPCA1 Vfrz 0 / 0.99 give results identical to 0.88?~~ **Answered 2026-11-13** (§6b) with the REPCA1 states
  now recorded: the PI's anti-windup limit, not Vfrz, holds the integrator through the fault.

- Why does B lose most of the offset in the first ~2 s (faster than τ ≈ 16–20 s)? Likely the post-fault voltage
  overshoot (1.087) drives a negative error that unwinds the integrator; not checked against the REPCA1 states (the app
  records REPCA1 VARs, not states).
- Is ±0.00362 p.u. the field deadband at Swift Air? Ask the client before reporting the offset as plant behaviour.
- Not run: dbd 0 on the infinite bus at 50 s (the PDF's run B covers it to 60 s on the older SAV).
