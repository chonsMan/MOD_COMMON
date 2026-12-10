# L03: REEC flags and Q/V gains — what VFlag, QFlag, PfFlag, Kqp, Kqi, Kvp and Kvi actually do

Learned 2026-10-21 by experiment on Swift Air (REGCA1 + REECA1 + REPCA1, MOD-026 play-in), then checked on
Rockland (REECA1 + REPCA1), E4 (REECC1 + REPCA1) and Gemini (4 x REECA1 + PLNTBU1). Every prediction below was
written down **before** its run; misses are kept and marked.

## 1. Symptom (the question)

- The engineer asked what flipping the REEC VFlag / QFlag does in each configuration and how Kqp, Kqi, Kvp and Kvi
  change the response, starting from a model that already matches its MOD-026 play-in.

## 2. Diagnosis (the reusable method)

1. **Read the block diagrams first** (`05_DOCS\PSSE Dynamic Models\Extracted\<MODEL>.pdf`, scanned images: render the
   page and zoom). Parameter lists are in `05_DOCS\PSSE Documentation\ModelLibrary.pdf` (text; REPCC is only there).
2. **Get a baseline that matches the play-in**, so every change is measured against a known-good run.
3. **Measure the plant's X** = dVt / dQ at the unit (p.u. on MBASE) from the slow part of the baseline (grid V
   constant). It sets the inner-loop numbers. Swift Air 0.23, Rockland 0.28, E4 0.26.
   X = dVt / dIq ≈ dVt / dQ at Vt ≈ 1, which is how §3's derivation uses it.
4. **Predict from the diagram, then run one change at a time** on copies of the DYR. Compare against the baseline:
   final Q, t90, overshoot, the kick in the first seconds, ring period and damping (unit Q minus baseline unit Q),
   and whether anything moves **before** the step (initialization or instability).
5. Tooling used (scratch only, nothing in `01_CLIENTS` or `02_WRK_DIR` was changed): the app's worker
   (`run_worker.py <config> <folder>`) with BENCH Vreg Step, *Playback file* = the client's `.plb` (MOD-026 cases) or
   *Step* -0.01 p.u. (other plants), tie-line stiffening off, DYR edited on a copy (rewrite the record on one line).

## 3. Root cause (how the models work — verified against the diagrams and runs)

### Chain

REPCA1 / PLNTB1 (plant: V or Q at the POC) --Qext, Pref--> REECA1 / REECC1 (unit: how Qext becomes Iq)
--Iqcmd, Ipcmd--> REGCA1 (converter: Tg lag, LVPL, high-V current management) --> network.

### REECA1 / REECC1 reactive path (REECA1 p. 841, REECC1 p. 848)

| PfFlag | QFlag | VFlag | Path to Iqcmd | Name |
|---|---|---|---|---|
| 0 | 0 | any | Qext / Vt_filt -> 1/(1+sTiq) | Plant-level Q / V control: REPC sets Q directly. **VFlag and Kqp/Kqi/Kvp/Kvi do nothing.** |
| 1 | 0 | any | P tan(pfaref) / Vt -> Tiq lag | Constant PF; the plant controller is ignored. |
| 0 | 1 | 1 | Q error -> (Kqp + Kqi/s) = Vset (Vmin..Vmax) -> V error -> (Kvp + Kvi/s) -> Iq | Local coordinated Q/V: the unit regulates its own terminal V, and the Q PI moves that V target until Q = Qext. |
| 0 | 1 | 0 | Vset = Qext + Vbias -> (Kvp + Kvi/s) -> Iq | Local V control; **Qext is read as a voltage**. Only works with a plant controller that sends a V command (or none). |
| 1 | 1 | 1 | As QFlag 1 / VFlag 1 but the Q target is P tan(pfaref) | PF via the local loops (still kicks on a V step). |

- The s2 (Q PI), s3 (V PI) and s4 (Tiq) states freeze while Voltage_dip = 1 (Vt < Vdip or Vt > Vup); Iqinj =
  Kqv (Vref0 - Vt) outside dbd1/dbd2 is added only then (state machine, Thld / Iqfrz).
- Vbias (CON J+21) is used only for QFlag 1 / VFlag 0 / PfFlag 0; in every other mode the model calculates it
  (VAR L+3). REECC1 has no Vbias at all.
- REECC1 = REECA1's Q path + battery SOC on the P path (Ipmin = 0 at SOCmax, Ipmax = 0 at SOCmin), no PFLAG.

### REPCA1 / PLNTB1 (REPCA1 p. 909, PLNTB1 p. 1019)

- RefFlag 1 (V control): e = Vref - (Vreg + Kc Qbranch) (VCFlag 0, droop) or |Vt - (Rc + jXc) Ibranch| (VCFlag 1),
  deadband dbd1/dbd2, emax/emin, PI (Kp, Ki; s2 frozen below Vfrz), lead-lag Tft/Tfv -> Qext (Qmin..Qmax).
- PLNTB1 = the same on a bus (`USRBUS`), adds RefFlag 2 (PF control), CON J+27 MVA base (0 = system base), outputs
  Wext/Pext in system p.u. to REAXBU1 / REAX4BU1 models on the units. REPCC adds Q/V rate limits, Vref/Qref limits,
  shunt (MSS) switching and a QVflag (Qcmd vs Vcmd output); its parameters are on the machine MVA base.

### REGCA1 (p. 795)

- Iqcmd and Ipcmd each through Tg. LVPL caps Ip at low V (Zerox..Brkpt) with rrpwr recovery; high-V reactive current
  management (Volim, Khv); low-V active current management (Lvpnt0..Lvpnt1).
- **Iqrmax / Iqrmin are rate limits on reactive current only during recovery after a fault, and only one of them
  is active: the upward limit when the initial Qgen > 0, the downward one when Qgen < 0** (block diagram note).

### Formulas that held (droop loop, REPCA1 VCFlag 0)

- Final dQ (p.u. of the controller base) = (dV - dbd) / (Kc + Xs), Xs = how much the POC voltage moves per p.u. of
  plant Q (0 at a stiff playback bus; E4 0.05, Gemini 0.003).
- Time constant tau = (1 + Kp (Kc + Xs)) / (Ki (Kc + Xs)); t90 = 2.3 tau. **Kp barely matters when Kp Kc << 1;
  Ki sets the speed.**

### Inner Q/V loop (QFlag 1 / VFlag 1): why the ring period is 2 pi / sqrt(Kvi Kqi)

The loop, small changes around the operating point (i = dIq, unit p.u.):

1. Q PI: Vset = (Kqp + Kqi/s) (Qext - Q).
2. V PI: Iqcmd = (Kvp + Kvi/s) (Vset - Vt). Tiq is not in this path (it is only on the QFlag 0 path).
3. Network: dVt = X i + dVg (X = dVt/dIq of the unit, dVg = the grid step). At Vt ~ 1, dQ ~ i.
4. Qext comes from REPCA1, ~50x slower (tau 53 s at Swift Air): constant over the few seconds of the ring.

With Kqp = Kvp = 0 (Swift Air as delivered has Kvp 0):

    i = (Kvi/s) [ -(Kqi/s) i - X i - dVg ]   ->   s^2 + Kvi X s + Kvi Kqi = 0

so wn = sqrt(Kvi Kqi) and zeta = Kvi X / (2 wn).

- Intuition: two integrators in a negative-feedback ring (the V PI integrates V error into Iq; the Q PI integrates
  the resulting Q error back into Vset with the opposite sign) are a harmonic oscillator, a mass on a spring;
  w^2 = the product of the two integral gains. Only a term proportional to i damps it (the dashpot): here X, the
  plant's own voltage rise per unit Iq.
- Why the period was exact and the damping was not (§7): the period depends only on the controller gains Kvi and
  Kqi. The damping depends on X and on every lag the derivation leaves out (Trv, Tg, the Qelec filter, Q = V Iq).
  These are the likely source of the 0.55 factor (not yet checked).

Full form (multiply through by s^2):

    [1 + Kvp (X + Kqp)] s^2 + [Kvi (X + Kqp) + Kvp Kqi] s + Kvi Kqi = 0

- Kqp adds to X in the damping term: zeta grows linearly with Kqp + X (H15, H6: Kqp 0 -> 1 removes the ring).
- Kvp adds damping (Kvp Kqi) and, by the algebra, should lengthen the period slightly (the leading coefficient grows).
  The period of the Kvp runs was not measured.
- Instant kick at the step (only the proportional paths act): i = -Kvp dVg / (1 + Kvp X) (H7: 0.6 MVAr).
- The measured period is the damped one, 2 pi / (wn sqrt(1 - zeta^2)): < 1 % different at zeta ~0.1; H4 (Kvi 5)
  measured 1.9 s vs 1.99 s for 2 pi / wn, consistent with that.
- **Lead for the Kvp instability (not verified):** Kvp (X + Kqp) in the leading coefficient is the gain of the
  algebraic loop Iq -> Vt -> Kvp -> Iq, which has no integrator. In continuous time it is harmless, but PSS(R)E solves
  it in steps with small lags (Tg, Trv, the network solution); a loop like that with a gain well above 1 can oscillate
  near the step rate, and DELT = 1/120 s is consistent with the 20-30 Hz seen. The ~2.5 threshold has not been
  derived from this.

## 4. Fix procedure (rules of thumb for tuning)

| Lever | Effect (verified) |
|---|---|
| REPC Ki | Speed of the whole plant response (tau ~ 1 / (Ki Kc)). x2 -> t90 halves (Swift 118 -> 61 s, E4 9.5 -> 4.7 s). |
| REPC Kp | Instant part only, Kp Kc of the final. Swift Kp x20: no visible change. Rockland (Kp Kc = 0.42): ~30 % comes at once (through Tfv). |
| REPC Kc | Final dQ ~ 1/Kc and tau ~ 1/Kc together. |
| QFlag 0 -> 1 (VFlag 1) | Adds a fast **kick** at a V step (the unit holds its terminal V for a moment, dQ ~ dVg / X at most), then the Q PI takes it back to Qext. Plant-level response and final unchanged. |
| Kvi | Size and speed of the kick: inner ring wn = sqrt(Kvi Kqi). Rockland Kvi 40 -> 8: kick slower and smaller, ring ~3 s. Swift Kvi 1 -> 5: kick 0.4 -> 0.9 MVAr, period 4.4 -> 2.0 s. |
| Kqi | How fast Q is pulled back to Qext; wn = sqrt(Kvi Kqi). Lower Kqi: slower, longer excursion (Swift 2 -> 0.4: period 10 s). Higher: shorter kick, faster ring (Rockland 0.5 -> 2.5: ~0.6 s). |
| Kqp | Damping of the inner ring (zeta grows linearly with Kqp + X): Swift Kqp 0 / 0.2 / 0.5 -> zeta 0.05 / 0.09 / 0.14; 1.0 -> no ring. But it also raises the high-frequency loop gain (below). |
| Kvp | Instant kick (-Kvp dVg / (1 + Kvp X)) and damping; **too high -> 20-30 Hz instability from t = 0** when Kvp (X + Kqp) > ~2.5 at DELT = 1/2 cycle (Swift: unstable at Kvp 6 with Kqp 0.2, at 15 with Kqp 0; Rockland at 20). |
| QFlag 1 + VFlag 0 under REPCA1 / PLNTBU1 / REAX4BU1 | **Does not initialize**: the V PI needs Vset = Vt ~1.0, so the plant controller must output ~1.0 > its Qmax. Q runs to a limit from t = 0 (Swift, Rockland, E4, Gemini). With Vbias = Vt0 - Qext0 (REECA1 only) it works: Swift became a fast local-V plant, t90 118 -> 21 s, same final Q. |
| PfFlag 1 | Q follows P, the plant controller is ignored: a MOD-026 V step gets no Q response. |

## 5. Worked example

### Swift Air MOD-026 baseline (model as delivered, client `.plb` played back)

- Files: `01_CLIENTS\Origis\Swift Air\02_MODELS` SAVs + `Swift_Air_Vg_Up/Dn_DYR.dyr`; profiles from
  `01_SCRIPTS\Vup.plb` / `Vdn.plb` (step at 4 s / 5 s, which match the play-ins). **The `.plb` copies in
  `02_MODELS` do not match the play-ins** (its `Vdn.plb` steps up at 5 s; its `Vup.plb` is 1.0184 -> 1.0248).
- REPCA1 Kp 0.05, Ki 1.3, Kc 0.0144, dbd +/-0.00362; REECA1 QFlag 0 / VFlag 1, Tiq 0.46; MBASE 158.4.

| Test | Play-in dQ / t90 | Model dQ / t90 | RMSE after step |
|---|---|---|---|
| 141.25 -> 142 kV | -19.1 MVAr / 121 s | -20.0 MVAr / 112 s | 1.6 MVAr |
| 142 -> 141.25 kV | +20.7 MVAr / 145 s | +20.0 MVAr / 118 s | 0.9 MVAr |

- Predicted from the droop loop: dQ = (0.00543 - 0.00362)/0.0144 = 0.126 p.u. = 19.9 MVAr, tau = 53 s, t90 123 s.
- The field ramps almost linearly for the first ~60 s; the model is exponential. Both settle to the same Q.

### Swift Air experiments (142 -> 141.25 kV)

| # | Change | Prediction | Result |
|---|---|---|---|
| H1 | VFlag 0 | identical | **Hit**: identical |
| H2 | Kqp/Kqi/Kvp/Kvi x10 (QFlag 0) | identical | **Hit**: identical |
| H3 | QFlag 1, VFlag 1 | same plant response + ~0.6 MVAr ring, 4.4 s, zeta 0.15 | **Hit on shape/period** (0.4 MVAr, 4.35 s); damping lower (0.09) |
| H4 | + Kvi 5 | period 2.0 s, bigger kick | **Hit** (1.9 s, 0.9 MVAr) |
| H5 | + Kqi 0.4 | period 10 s, longer excursion | **Hit** (10.3 s, 0.57 MVAr) |
| H6 | + Kqp 1 | ring gone | **Hit** |
| H7 | + Kvp 1 | 0.7 MVAr instant kick, no ring | **Hit** (0.6 MVAr) |
| H8 | + Kvp 50 | stiff but stable | **Miss**: 20 Hz oscillation from t = 0 (limit between Kvp 4 and 6) |
| H9 | QFlag 1, VFlag 0, Vbias 0 | fails to initialize | **Hit**: Q runs away from t = 0 |
| H10 | same, Vbias 0.978 | well damped, ~30-40 s, same final | **Hit**: t90 21 s, same final |
| H11 | PfFlag 1 | flat | **Hit**: POC Q -0.1 MVAr |
| H12 | REPCA1 Kp 1.0 | no change | **Hit** |
| H13 | REPCA1 Ki 2.6 | t90 ~60 s | **Hit**: 61 s |
| H16 | REGCA1 Accel sets the Kvp limit | — | **Miss**: Accel 0.7 vs 1.0 changes nothing |
| H17 | Kqp in the Kvp limit | — | **Hit**: Kqp 0 moves the limit from 4-6 to 10-15; a slower Trv (0.02) does not help |

### Other plants (grid -0.01 p.u. at 5 s)

| Plant | Change | Prediction | Result |
|---|---|---|---|
| Rockland (Q1/V1, Kvi 40, Kqi 0.5) | baseline | 3.3 MVAr, fast kick then slow 20 s | **Hit**: 3.2 MVAr, kick ~2.8 MVAr decays in ~1.5 s |
| | QFlag 0 | kick gone | **Hit**; Q even dips 0.4 MVAr first (constant Iq: Q ~ V) |
| | VFlag 0 | fails to initialize | **Hit** |
| | Kvi 8 / Kqi 2.5 | slower kick, ~3 s ring / shorter kick, ~0.6 s ring | **Hit** both |
| | Kvp 10 | 20 Hz instability | **Miss**: stable (Kqp 0 here); unstable at Kvp 20 |
| | PfFlag 1 | flat | **Partly**: flat final, but the local V loop still kicks |
| E4 (REECC1 Q0/V0) | baseline | 5.4 MVAr, t90 13 s | **Miss on size**: 4.1 MVAr, t90 9.5 s; the POC isn't stiff (Xs 0.05). With Xs: 4.1 MVAr, 9.7 s |
| | VFlag 1; gains x5 | identical | **Hit** both |
| | QFlag 1 / VFlag 1 | same + small unringing kick | **Hit** (0.7 MVAr) |
| | QFlag 1 / VFlag 0 | fails to initialize | **Hit** (no Vbias in REECC1) |
| | PfFlag 1 / REPCA1 Ki x2 | flat / t90 halves | **Hit** both (4.7 s) |
| Gemini (4 units, PLNTBU1) | baseline | 23.2 MVAr, t90 80 s | **Miss on size/speed**: 20.9 MVAr, 60 s (POC not stiff). POC Q first dips 8 MVAr the wrong way (network, units unchanged) |
| | VFlag 1 / QFlag 1 VFlag 1 / one unit only | identical / small kicks, no hunting / one unit kicks | **Hit** all |
| | QFlag 1 / VFlag 0; PfFlag 1 | fails to initialize; flat | **Hit** both |

### Shallow Basket, PSLF reec_a (added 2026-10-29)

PV + BESS, repc_d (`ki` 2.3 in the DYDs used here), the six original MOD-026 scripts run standalone. reec_a changed in
all seven `MOD_PSLF\02_WRK_DIR\01_MODELS` DYDs: `vflag` 0 → 1, `qflag` 0 → 1, `kqp` 1.0 → 0.10, `kqi` 5.0 → 0.001.
Error = RMS difference from the measured play-in (verified; no prediction was written down first):

| Test | Judged on | Before | After |
|---|---|---|---|
| Vreg down (352 → 347) | Q | 0.82 MVAr | **1.49** MVAr |
| Vreg up (364 → 369) | Q | 0.83 MVAr | **1.40** MVAr |
| Fref BESS charging, down / up | P | 0.68 / 0.43 MW | same |
| Fref BESS discharging, down / up | P | 1.70 / 1.95 MW | same; Q settles −2.2 instead of −3.4 MVAr (measured 0) |

- Same final Q in the Vreg tests (about 28.6 MVAr): the plant droop sets the size, as above.
- **Slower:** Q took about 15 s to settle instead of about 5 s after the first jump. Estimate: with QFlag 1 the
  inner Q loop is now in the path, and Kqi 0.001 leaves it almost purely proportional with a low Kqp 0.1. The measured Q is
  faster still and overshoots, so the fit got worse.
- Active power is unaffected (reec_a's Q/V path only); the BESS-only cases barely change because the PV was offline.
- Later, the GUI DYD with repc_d `ki` 6.3 rose fast with no overshoot: the plant `ki` dominates the speed (L05).

### What the POC sees: voltage and Q

POC = the point the app measures: bus 101 (138 kV), the REPCA1-regulated bus, on branch 101 -> 100 (not checked
that it is the MPT high-side bus). Positive Q = the plant exporting; a voltage drop at the POC makes the plant export
more. Numbers are from the runs above.

**Swift Air (142 -> 141.25 kV played back at 5 s).** POC voltage 1.02901 -> 1.02352 p.u. (-0.757 kV) in every run,
within 0.05 kV of the baseline even when Q ran away or oscillated: the play-back holds it. Every setting shows up only
in POC Q.

| Change | POC Q |
|---|---|
| Baseline, H1 VFlag 0, H2 gains x10 | 0 -> +20.1 MVAr over about 2 minutes (t90 118 s). All three identical. |
| H3-H7: QFlag 1 / VFlag 1 and its gain variants | Same +20 MVAr over 2 minutes, plus an extra 0.3-0.9 MVAr in the first second or two after the step, in the same direction as the final change, ringing out within 20-30 s. Kvi 5 gives the biggest kick (0.9); Kqp 1 the smallest and best damped. |
| H8 Kvp 50, H14 Kvp >= 6 | Oscillates by tens of MVAr (up to about -96 / +84 MVAr) at 20-30 Hz from t = 0, before any step. The voltage stays put only because the play-back holds it. |
| H9: QFlag 1 / VFlag 0, Vbias 0 | From t = 0, before the step, Q falls to about -141 MVAr (absorbing). The unit's terminal voltage drops to 0.80 p.u. and its undervoltage relay trips it at 24.4 s; Q then reads +2.7 MVAr with the unit offline. |
| H10: the same with Vbias 0.978 | Same +20.4 MVAr final in about 20 s instead of 2 minutes; at its largest 12 MVAr ahead of the baseline. |
| H11 PfFlag 1 | Stays at about 0 (-0.1 MVAr). No voltage support. |
| H12 REPCA1 Kp x20 | Same as the baseline (within 0.3 MVAr). |
| H13 REPCA1 Ki x2 | Same +20 MVAr, twice as fast (t90 61 s); up to 5 MVAr ahead of the baseline. |

**Other plants (grid stepped -0.01 p.u. at 5 s).** The step comes from the grid, so the POC voltage first drops by
about 0.01 p.u.; the plant's added Q then pulls some of it back (mpu = 0.001 p.u.).

| Plant / change | POC Q | POC V |
|---|---|---|
| **Rockland** baseline | +3.2 MVAr, including a fast kick of about 2.8 MVAr | 0.99975 -> 0.98986: almost no pull-back (stiff POC) |
| QFlag 0 | Same final; kick gone, Q dips briefly | Same |
| Kvp 10 | Bigger kick (+3.8 MVAr more than the baseline) | +0.14 mpu, too small to matter |
| VFlag 0 | Runs to about -43 MVAr before the step | Sags 1.2 mpu |
| PfFlag 1 | -0.5 MVAr (no support) | Ends 0.13 mpu lower than the baseline |
| **E4** baseline, VFlag 1, gains x5 | +4.1 MVAr (all identical) | Drops to 0.98979, recovers to 0.99135: about 16 % of the step comes back |
| QFlag 1 / VFlag 1 | +0.8 MVAr kick | +0.27 mpu during the kick |
| QFlag 1 / VFlag 0 | Runs to about -106 MVAr before the step | **Sags to 0.967 p.u. (-3.3 %) before the step** |
| PfFlag 1 | -0.6 MVAr | No recovery; ends 0.98972 |
| REPCA1 Ki x2 | Same +4.1, twice as fast | Recovers twice as fast |
| **Gemini** baseline, VFlag 1, one-unit Q1/V1 | +20.9 MVAr | 0.98994 -> 0.99021 (0.27 mpu back) |
| QFlag 1 / VFlag 1, all four units | Same final, plant kick about +4.7 MVAr | About the same |
| QFlag 1 / VFlag 0 | Runs to about -210 MVAr before the step | Sags 1.8 mpu |
| PfFlag 1 | -8.3 MVAr, the wrong way: with the units' own response removed, this is the network's 8 MVAr wrong-way dip | No support |

What this means:

- **The POC voltage is set by the source.** In the MOD-026 play-back it is the field data, so every setting shows up
  only in POC Q. With a grid step the plant pulls back only dQ x Xs: about 0.0016 p.u. of the 0.01 step at E4, and
  0.03-0.1 % of nominal voltage (under 0.2 kV) at Rockland and Gemini.
- **QFlag 0 vs 1, the REEC gains and REPCA1 Kp** only change the first few seconds at the POC, by under 1 MVAr per
  unit (about 5 MVAr for Gemini's four units together): too small to see in a MOD-026 Q plot.
- **REPCA1 Ki and Kc, and local voltage control with Vbias set**, change the 2-minute shape a MOD-026 comparison
  actually measures.
- **Three settings show at the POC before any disturbance:** QFlag 1 / VFlag 0 without Vbias and too much Kvp make Q
  run away or oscillate from t = 0, and on a weak POC (E4) that drags the voltage down. PfFlag 1 simply removes all
  voltage support.

## 6. Checklist

- Before touching a REEC gain, read QFlag: **with QFlag 0 the Kqp/Kqi/Kvp/Kvi gains and VFlag are dead.**
- The plant-level MOD-026 shape is the REPC droop loop: final dQ = (dV - dbd)/(Kc + Xs), tau = 1/(Ki (Kc + Xs)).
  Tune Ki for speed and Kc for size; Kp only matters when Kp Kc is not small.
- QFlag 1 / VFlag 1 adds a fast kick against the V step; Kvi sizes it, Kqi ends it, Kqp (and Kvp) damp it.
- Keep Kvp (X + Kqp) well below ~2.5 at DELT 1/2 cycle, or the model oscillates at 20-30 Hz from t = 0.
- QFlag 1 / VFlag 0 under a Q-output plant controller does not initialize; look for anything moving before the
  disturbance.
- When the prediction for size or speed is off, check whether the POC is stiff (Xs).

## 7. Open questions

- The inner-ring damping came out at ~0.55x the simple formula zeta = Kvi (Kqp + X)/(2 wn) (period was exact).
  Not explained yet. The derivation in §3 points at the lags it leaves out (Trv, Tg, Qelec filter) and the
  Q = Vt Iq approximation.
- The Kvp limit was found by bisection, not derived: a single-delay analysis predicted Kvp ~19 for Swift Air (it
  was 4-6). Is the threshold a property of the network-solution / integration order at DELT = 1/2 cycle? A run at
  DELT = 1/4 cycle would show (the app does not expose DELT for MOD runs). Lead: Kvp (X + Kqp) is the gain of the
  integrator-free loop Iq -> Vt -> Kvp -> Iq (§3 derivation).
- Gemini's 8 MVAr wrong-way dip at the POC when the units hold constant current: split it into charging (~V^2) and
  I^2 X losses.
