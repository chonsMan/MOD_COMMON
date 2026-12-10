# L10: Tuning REEC to PSCAD in an MQT — which parameter changes which part of the shape

Learned 2026-12-02 on Robin ES (PSS®E 36.6; REGCA1 + REECC1 + REPCA1, 400 MW BESS, 2280 x 210 kW), MISO MQT,
PSCAD results as the benchmark. Engineer's rules for the exercise: only REEC parameters may change, and of those only
the time constants and the two PI controllers' Kp / Ki (Vref0 allowed as a labelled what-if). REGC, REPC and relays
fixed. DYR: `MOD_PSSE\02_WRK_DIR\Robin MQT\ModelDYR_Robin_forClaudeTesting.dyr` (REECC1 gains set by the engineer
to arbitrary values to be rediscovered). Readable version with plots: [L10_REEC_Tuning_to_PSCAD_MQT.pdf](L10_REEC_Tuning_to_PSCAD_MQT.pdf).
Goal behind it: an auto-tune function for the REEC models against PSCAD MQT data. §8 is the design that came out of it.

## 1. Symptom (the question)

- Given PSCAD MQT results, tune REECC1 (Kqp, Kqi, Kvp, Kvi, Trv, Tp, Tiq, Tpord) so that PSS®E matches. Tune on one
  voltage test and one frequency test; the other tests should then line up without being tuned.
- Starting REECC1 (the "start" set): Kqp 7, Kqi 1, Kvp 2.1, Kvi 18, Trv 0.01, Tp 0.01, Tiq 0.1, Tpord 0.01;
  PfFlag 0, VFlag 1, QFlag 1, PQflag 0 (Q priority); Kqv 2, dbd1/dbd2 ±0.1, Vdip 0.9, Vup 1.1, Vref0 0, Imax 1.

## 2. Diagnosis (the reusable method)

1. **Make the test grid match the PSCAD grid before touching a gain.** Compare the POC (and POI) *voltage* first. If
   the voltages don't overlay, every REEC change will be bending the model to cover a network difference.
   Robin's PSCAD plays each profile on a **stiff POI, scaled by the pre-event voltage**: Vpoi = 0.988 x 0.25 = 0.247,
   0.988 x 0.5 = 0.494 during the LVRT dips while the plant pushes 125 MVAr into it; SVD 0.9954 x 1.02 = 1.0153;
   HVRT 1.0043 x 1.19 = 1.195. The app's MISO SCR 3 cases put the profile behind the slack's ZSORCE (0.0817 pu on
   100 MVA): in the 0.25 dip PSS®E's POC voltage sat at 0.61 pu vs PSCAD 0.28 (Verified). Study runs here used the SCR
   1000 case of the same operating point and played V0 x profile, after which the voltages overlay.
2. **Read which blocks are live for the flags** (`05_DOCS\PSSE Dynamic Models\Extracted\REECC1.pdf`, p. 848).
   PfFlag 0 / VFlag 1 / QFlag 1: Qext -> Q PI (Kqp, Kqi) -> Vset -> V PI (Kvp, Kvi) -> Iqcmd. **Tp filters Pelec only
   for PfFlag 1; Tiq exists only on the QFlag 0 path.** Both are dead here (swept x20 / x5: identical to the bit).
3. **Know when the integrators are frozen.** Voltage_dip = 1 when Vt < Vdip or Vt > Vup: s2 (Q PI) and s3 (V PI)
   freeze, the proportional paths stay live, and Iqinj = Kqv x (Vref0 - Vt_filt outside dbd) is added. Every Robin
   LVRT dip is below 0.9 pu, so **LVRT never exercises Kqi or Kvi**.
4. **Sweep one parameter at a time (x0.1 .. x10) on every test** and note which *part* of which trace moves (§3 table).
5. **Look at the internals, not just POC P/Q**: STATE K (Vt_filt), K+2 (Q PI = Vset), K+3 (V PI), K+5 (Pord), VAR L+2 /
   L+3 (Ipcmd / Iqcmd), REPCA1 STATE K+2 / K+3 (Q PI / Qext). They showed (a) the start set chatters (Iqcmd std 0.036
   pu at steady state, Iqcmd ≠ s3), (b) the slow Q creep after each LVRT recovery is REPCA1's Qext winding up to its
   Qmax during the dip (0.434 -> 0.485) and decaying, not REEC.
6. **Compare inverter-level currents with PSCAD** (Iq = Q / V / MBASE at the unit) to find what law PSCAD follows in
   a dip (§3, Vref0).
7. **Fit, then cross-validate on the tests you did not fit.** A fit that only looks good on its own test has fitted
   the parameters that test cannot see.

Tooling (scratch study, nothing in the app, the cases or the DYR changed):
`MOD_PSSE\02_WRK_DIR\_runs\_reec_tuning_Robin\_tools`: `tune_lib.py` (runs a MISO MQT playback with any REECC1 CON
set, reusing `V2_SCRIPTS\Plant_Tools_v2` read-only; `grid` stiff / scr3), `par.py` (N PSS®E processes; 20 at once
worked on this licence, a 60 s LVRT takes ~17 s), `compare.py` (PSCAD overlay + RMS score), `autotune.py` (pattern
search in log space, per-test scaling), PSCAD channels exported with `MOD_COMMON\mod_runner\overlays.read_pscad`.

## 3. Root cause (how each parameter shapes the response — verified by the runs)

### What each REECC1 parameter does at Robin's flags

| Parameter | Where it acts | What it does to the shape | Which MQT sees it |
|---|---|---|---|
| **Kvp** | V PI proportional; **live during a dip** | Adds Kvp x (Vset - Vt) to Iq in the dip: higher Kvp -> more Q, less P (Q priority) in LVRT (0.5 dip: Kvp 2.1 -> 248 MVAr, 0.5 -> 233, 0 -> 214; PSCAD 151). Speeds the inner loop: wins the HVRT "race" (below). Too high -> high-frequency chatter (see Kvp·Kqp limit). | LVRT (dip level), HVRT (race), all (chatter) |
| **Kqp** | Q PI proportional | Sets the inner-loop gain: τ_inner ≈ (1 + Kvp(X+Kqp)) / (Kvi(X+Kqp)) when Kqi is small. Lower Kqp -> slower Q rise on SVD (x0.1: visibly sluggish, cost 0.06 -> 1.4). Multiplies the chatter risk with Kvp. | SVD, HVRT |
| **Kvi** | V PI integral; frozen in a dip | Speed of the Q response to small V steps (x0.3: cost x30; x0.1: Q drifts for minutes). Barely visible in LVRT (frozen). | SVD, HVRT |
| **Kqi** | Q PI integral; frozen in a dip | **Not identifiable on SVD** (cost flat from x0.1 to x10) because REPCA1 already integrates the Q error; becomes useful only when Kqp is small (joint fit moved it to ~3). | weak everywhere |
| **Trv** | Vt filter (feeds both the V PI and Kqv) | Small values: no visible effect; large (x3, x10 of 0.018 s) add a lag and a bump at each step. Slightly shapes the dip entry / exit. | weak; upper bound only |
| **Tpord** | P order lag (Pref -> Ipcmd) | **The only frequency lever.** Delays the P change in HFRT / LFRT. Best 0.04 s on both (P RMS 1.97 MW LFRT, 2.85 MW HFRT; 0.01 s: 6.2 / 10.0; 0.12 s: 16 / 31). Frozen in a dip, so no LVRT effect. | HFRT, LFRT |
| Tp | Pelec filter, PfFlag 1 path | none here | — |
| Tiq | QFlag 0 path | none here | — |
| *Vref0 (what-if)* | Reference of Iqinj = Kqv(Vref0 - V) in a dip | 0 = initial Vt (1.085 at Robin's units). PSCAD's in-dip ΔIq fits **Kqv 2, dbd 0.1, Vref0 1.0** exactly (0.5 dip: 2 x (1.0 - 0.697 - 0.1) = 0.406 vs PSCAD 0.415; 0.7 dip: 0.148 vs 0.160). With 1.0 LVRT improves (18.6 -> 11.7 % on the tuned set) but HVRT gets worse (1.7 -> 5.3 %). | LVRT, HVRT |

### The chatter limit (extends L03)

- Start set Kvp 2.1, Kqp 7: Kvp(X+Kqp) ≈ 15 -> steady-state chatter (POC Q ±15 MVAr on SVD, ripple ~70 Hz in HVRT,
  2.1 MVAr std on LVRT pre-event). Kvp ≤ 0.5 at Kqp 7, or Kvp 1.2-2.1 at Kqp 1.2-2.2 (product ≈ 2.5-5): no chatter
  (std 0.000). L03 found ~2.5 at DELT 1/2 cycle; here DELT 0.002 s, threshold between 5 and 15 (Estimate: not bisected).

### The HVRT race

At 1.19 pu on the POC the unit terminal voltage starts above Vup 1.1. If the V PI pulls Vt below 1.1 (by absorbing
Q) before the dip logic latches, the integrators stay live and Q follows PSCAD to about -340 MVAr. If not, s2/s3
freeze at Vt ≈ 1.13 and Q sticks at about -200 MVAr (SVD-only fit, the client's original gains). Kvp (and Kqp) decide
the race. PSCAD never freezes there.

### The structural conflict (why one gain set can't fit every test)

- LVRT wants **Kvp ≈ 0** (no proportional current on top of Kqv in the dip) and ideally Vref0 = 1.0.
- HVRT wants a **fast inner loop** (Kvp ~1-2) to keep Vt under Vup, and dislikes Vref0 = 1.0.
- SVD wants Kvi(Kqp+X) in a narrow band and no chatter.
- PSCAD's controller does all three because its dip logic is not REECC1's. The residual is model structure (Kqv
  reference, freeze logic, Imax 1.0 vs PSCAD's ~1.06 current limit), not tuning.

### Other mismatches that are not REEC (leave them alone in an REEC tune)

- P recovery after an LVRT dip: PSCAD ramps in ~0.2 s, PSS®E is instant (REGCA1 rrpwr / LVPL, fixed).
- Q creep after recovery: REPCA1 Qext wind-up (fixed).
- HFRT Q: PSCAD returns to about -8 MVAr after the P drop, PSS®E stays at +30-60 MVAr with every REEC set tried
  (REPCA1 voltage control reacting to the P change; Estimate, not split further).
- EMT spikes at each voltage edge (PSCAD -170 MVAr at recovery): blank ±30 ms around edges when scoring.

## 4. Fix procedure (how to tune an REEC to PSCAD)

1. Match the grid (stiff POI, V0 x profile) and the operating point; check V overlays.
2. Read the flags; list the live parameters (Tp / Tiq are dead at PfFlag 0 / QFlag 1).
3. Voltage (AVR) first: fit **Kqp, Kvi (and Kvp, Trv)** on a test that stays inside Vdip..Vup (SVD). Fit
   **jointly** with HVRT (it is the only test that sees the speed of the loop near the Vup boundary). Hold LVRT out
   as the check. Score voltage tests on Q.
4. Frequency (PFR) second, it is one parameter: **Tpord** from LFRT, check on HFRT, scored on P. Robin: 0.04 s on
   both. Why second (engineer, 2026-12-09): an untuned voltage loop shows up as Q error in the frequency tests too
   (White Pine's randomized start: LFRT Q 5.6 % vs P 0.8 %, HFRT Q 7.2 % vs P 1.3 %; 0.2-0.5 % Q once the voltage
   loop is tuned), so a frequency fit made before it fits around the wrong error.
5. Check for chatter (pre-event Q / Iqcmd std) in every run.
6. Report the residual per test and say which part is structural (dip law, current limit, REGC, REPC).

## 5. Worked example (Robin, scores = RMS of POC P and Q error, % of 400 MW, ±30 ms blanked)

| Test | start set | client original | LVRT-only fit | SVD-only fit (+ Tpord 0.04) | **tuned** (SVD+HVRT, Tpord 0.04) | tuned + Vref0 1.0 |
|---|---|---|---|---|---|---|
| LVRT | 18.75 | 11.89 | 10.88 | 11.72 | 18.63 | 11.69 |
| SVD | 1.45 | 0.21 | 11.42 | **0.063** | 0.180 | 0.180 |
| HVRT | 2.37 | 6.55 | 8.64 | 7.65 | **1.74** | 5.33 |
| HFRT | 4.02 | 3.73 | — | 3.76 | 3.74 | 3.74 |
| LFRT | 1.55 | 0.48 | — | 0.40 | **0.38** | 0.38 |

Gain sets:

| Set | Kqp | Kqi | Kvp | Kvi | Trv | Tpord |
|---|---|---|---|---|---|---|
| start | 7 | 1 | 2.1 | 18 | 0.01 | 0.01 |
| LVRT-only fit | 0.022 | 3.16 | 0.001 | 0.076 | 0.024 | 0.01 |
| SVD-only fit | 4.55 | 0.018 | 0.066 | 2.08 | 0.018 | 0.01 |
| tuned (SVD + HVRT) | 1.245 | 2.81 | 1.18 | 5.69 | 0.0071 | 0.04 |
| client original (for reference, not used by the fits) | 3 | 10 | 0.1 | 8 | 0.01 | 0.01 |

What the table teaches:

- **LVRT alone overfits.** Its best fit has Kvi 0.076 because LVRT never sees Kvi; on SVD that set is 180x worse than
  the SVD fit (Q takes minutes).
- **SVD alone underfits HVRT** (loses the race) and **SVD + HVRT loses LVRT** (Kvp). Every test constrains a
  different part of the model; pick the fit tests for what they exercise, not by name.
- The client's original set lands near the SVD-only fit on SVD / LFRT and, like it, loses the HVRT race.

3-test joint fit (LVRT + SVD + HVRT): see §5b.

## 5b. Three-test joint fit (LVRT + SVD + HVRT, each divided by its start-set cost)

| Fit | Start point | Normalized cost (1.0 = start set) | Where it went |
|---|---|---|---|
| Plain | tuned set | 0.617 -> 0.615 | No move at ±½ decade or ±¼ decade; only Kqp 1.245 -> 1.66 at ⅛ decade. **The SVD + HVRT set is already the 3-test optimum.** Lowering Kvp to help LVRT drops HVRT over the freeze cliff, which costs more. |
| Vref0 = 1.0 (what-if) | tuned set | ≥ 0.70 after 3 iterations (stopped) | Pushed Kvp up to 3.7 and Kvi to 18 to win back HVRT. Vref0 1.0 helps LVRT and hurts HVRT more: **not the fix on its own.** |

Conclusion (Verified for Robin): with REECC1 at these flags and only time constants / PI gains free, the best
compromise is the tuned set. The LVRT residual (~11-18 %) is structural: the dip current law (Kqv reference, Kvp
in the dip, Imax) differs from PSCAD's. Changing it needs parameters outside the allowed set, and Vref0 alone is not
enough.

## 5c. Full MISO MQT with the tuned set, against every PSCAD test (2026-12-03)

The tuned set went into `01_MODELS\ModelDYR_Robin_2026.08.06_REECtuned.dyr` (and `_NoHR`): the engineer's 08.06 DYR
with only Kqp 1.245, Kqi 2.812, Kvp 1.181, Kvi 5.692, Trv 0.007113, Tpord 0.04 changed. Note: 08.06's own REECC1
gains (Kqp 3, Kqi 10, Kvp 0.1, Kvi 8, Trv 0.01, Tpord 0.01) are not the testing DYR's this study started from (Kqp 7,
Kqi 1, Kvp 2.1, Kvi 18), so "before" below is the engineer's set. Run `_runs\20261203_213814_mqt_Robin_REECtuned`
used the engineer's settings of `20261203_123541` (SCR 3 for flat / fault, 20 for the SCR test, 1000 elsewhere,
as PSCAD) with only the DYR changed; plus the no-headroom DYR for the two SFD no-headroom points, which the 12:35 run
lacked (so their gain is not the tuning). Scores: RMS PSS®E − PSCAD at the POC from 5 s on, in MVAr / MW (not the %
of §5). Verified.

| Test | Q before → tuned | P before → tuned | Note |
|---|---|---|---|
| HVRT | 35.1 → 9.2 | 4.2 → 4.6 | the fitted test: Q now follows PSCAD's absorb / recover shape |
| SVD | 10.8 → 11.1 | 0.5 → 0.4 | unchanged |
| 3-phase fault | 26.8 → 24.4 | 19.2 → 19.4 | |
| HFRT / LFRT | 12.4 → 12.7 / 6.0 → 6.1 | 2.5 → 0.9 / 2.3 → 1.8 | Tpord, as §4 |
| LVRT | 36.7 → 39.9 | 45.6 → 60.0 | worse: see below |
| PVT HV / LV / HF / LF | about equal | about equal | relay tests: REEC doesn't matter; PSS®E trips LV at 10.55 s, PSCAD ~0.8 s later |
| Flat runs | unchanged (Pmax/Qmax 12 MVAr) | unchanged | not REEC (§3, other mismatches) |
| SCR test | 21 → 59 | 143 → 212 | not like with like: see below |

- **LVRT gets worse in the partial dips** (0.5 pu at 30-33 s, 0.7 pu at 40-46 s): PSCAD ~150 MVAr / ~200 MW, PSS®E
  ~230 MVAr / ~50 MW before and ~0 MW tuned. Q priority within the current limit pushes P out. This is the §5b
  structural residual (dip law: Kqv, PQ priority, Imax), and the tuning moved it the wrong way. The deep dips match.
- **Weak grid, first look (no faults):** with the tuned set the plant oscillated (about ±60 MVAr, ±50 MW,
  sustained) at SCR 1 of the SCR test; the 08.06 set tripped at SCR 1.5 (76.1 s). That pointed at Kvp 0.1 → 1.18.
- **Corrected the next day (SCR test with the BPM's fault at each change, MQT v2 step 5):** both sets ride through
  every fault down to SCR 1.5 and both oscillate at SCR 1 (about ±100 MVAr); neither trips. So the SCR 1 oscillation
  is not the tuning's, and the 08.06 trip came from the test without faults. Both pass the BPM (stable for SCR ≥ 3).
  PSCAD trips ~1.5 s after the fault at SCR 2; PSS®E's Q spikes at each clearing (600-1000 MVAr) are far bigger than
  PSCAD's. Verified (scratch runs, SCR on the line, 6 cycles; PSCAD shifted −5 s).
- **The SCR test is a different event in PSCAD** unless the app's applies the faults: Robin's PSCAD / TSAT fault the
  POC (4 cycles) at 15 … 85 s and change the SCR as each clears; the MISO sheet changes it at 10 … 80 s. Since step 5
  the app faults before each change (BPM: 6 cycles), so with the overlay shifted −5 s the events line up.
- **Check the overlay files by their content**, not their names: the review found 5.1.9-2 (PVT LV) assigned
  `PVT_03` (f to 74.5 Hz, the HF test) instead of `PVT_02` (V to 0). `PVT_02`'s "doesn't look like p.u." note is
  a false alarm: its V is 0 from 10 s on.

## 6. Checklist

- Do the POC voltages overlay? If not, fix the grid (stiff POI, V0 x profile), not the REEC.
- Which flags? PfFlag 0 / QFlag 1: Tp and Tiq are dead. QFlag 0: Kqp/Kqi/Kvp/Kvi are dead (L03).
- Is the test inside Vdip..Vup? If not, Kqi / Kvi can't be identified from it; Kvp, Kqv, Vref0 and Imax rule.
- Pre-event chatter? Lower Kvp·(X + Kqp).
- HVRT: does the unit's Vt stay below Vup? If it freezes, the inner loop is too slow.
- Frequency: Tpord only. Fit on LFRT, check HFRT.
- Always cross-validate on the tests not fitted, and report the structural residual separately.
- Before scoring, check each PSCAD file's content against its test (what moves, how far, when): a wrong
  assignment looks like a bad model.
- After tuning, run the SCR test (with its faults) for both the old and the tuned set: a weak-grid change must be
  judged against the old set, not alone (on Robin both oscillate at SCR 1, which first looked like the tuning's).

## 7. Open questions

- The exact chatter threshold of Kvp(X + Kqp) at DELT 0.002 s (between ~5 and ~15 here; not bisected).
- Is PSCAD's dip law really Vref0 = 1.0 or a fixed 1.0 pu reference in the OEM controller? An OEM manual would
  settle it. Its current limit (~1.06 pu at the inverter) vs REECC1 Imax 1.0 is a second structural difference.
- The Kvi / Kqp trade-off is only partly a ridge: Kqp x½ with Kvi x2 halves the cost rise, the other direction makes
  it worse (Estimate: Kvp and the lags left out of the τ formula).
- The app's MISO SCR 3 cases vs PSCAD's stiff POI: should the MQT runs (or only the PSCAD comparison) use the stiff
  POI? A question for the engineer; nothing changed. (2026-12-03: the engineer's runs now use SCR X = 1000 where
  PSCAD did.)
- Why does Robin oscillate at SCR 1 with either set, and why are PSS®E's Q spikes at fault clearing so much larger
  than PSCAD's? (Kvp is no longer the suspect: the 08.06 set, Kvp 0.1, oscillates too.)
- ~~Should the app's SCR test apply a fault at each SCR step, as PSCAD's does?~~ Yes, built 2026-12-04 (MQT v2 step 5).

## 8. Design notes for the auto-tune function

- Inputs: PSCAD .psout per test (`overlays.read_pscad`), the DYR, the REEC flags. Read the flags first and tune
  only the live parameters (drop Tp / Tiq at PfFlag 0 / QFlag 1).
- Grid: reproduce the PSCAD source (stiff POI, V0 x profile) and verify V overlays before any fit; stop if not.
  Check the **slack bus** voltage against PSCAD's POI V, not the POC's; the app plays MQT voltage profiles × V0 since
  2026-12-10. **L12** has the method, the Robin numbers and the auto-tuner's plots.
- Objective: RMS of POC Q for a voltage test, P for a frequency test (engineer, 2026-12-09), edges blanked ±30 ms,
  in % of MFO; chatter is caught by the RMS itself. **Sum the tests' scores; don't divide each by its starting
  cost.** The division makes the answer depend on where it starts: on Robin from the engineer's 08.06 set (SVD
  0.29 %, HVRT 9.2 %) SVD outweighed HVRT 30 to 1 and the fit stopped at HVRT 2.6 %, while the study's start reached
  2.05 %. Summed, both starts reach the same set (HVRT 2.04-2.10 %, SVD 0.30 %; Verified 2026-12-10, engine).
- Search: log-space pattern search with parallel PSS®E runs (cache runs by parameter set). Multiple starts: the HVRT
  race has two basins (frozen / not frozen); the fit started from the slow side stalled at 0.48, from the fast side
  reached 0.43.
- Test roles: Tpord <- LFRT (check HFRT). Kqp / Kvi / Kvp / Trv <- SVD + HVRT (check LVRT). Report Kqi as weakly
  identified unless Kqp is small.
- Output: per-test residual table + which residual is structural (Kqv / Vref0 / Imax / REGC / REPC), so the engineer
  sees what tuning can't fix and can decide on parameters outside the allowed set.
- Weak-grid stability check (designed 2026-12-03, **not adopted**: the engineer agreed SCR 1 is too strict a
  requirement). If wanted later: per candidate, a ±2 % source step at Pmax, ~10 s, at SCR_min (BPM SCR 3 with a
  margin, PSCAD's own stable limit, or "no worse than the client's DYR"); pass = damping ratio ≥ 0.3 (log decrement
  of Q, as `bpm_eval.py`), no sustained oscillation (Q pk-pk over the last 3 s under a few MVAr), no trip. A hard
  constraint (reject the candidate), not a penalty, so a good HVRT fit can't buy instability. Expected effect
  (Estimate, from the first look): it caps Kvp (maybe Kvi), so HVRT / SVD fit a little worse; frequency tests (Tpord)
  and LVRT (dip law) barely move. The SCR test with faults (§5c) then showed the 08.06 set oscillating at SCR 1 too,
  so on Robin the check would likely reject neither set at SCR 1 more than the other.
