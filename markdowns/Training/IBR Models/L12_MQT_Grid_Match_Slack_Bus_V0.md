# L12: Match PSCAD's grid before comparing or tuning: check the slack bus, play profiles × V0

Taught 2026-12-09 / 10 on PSS®E 36.6, Robin ES (400 MW BESS: REGCA1 + REECC1 + REPCA1), the app's MISO MQT against
the client's PSCAD results, while building the REEC auto-tuner (`MOD_PSSE\markdowns\REEC_AutoTune_Plan.md` §7-§8).
Builds on L10 §2.1 (PSCAD plays V0 × profile on a stiff POI) and L05 §8 (V0 = the voltage behind the slack's ZSORCE).
Readable version with the plots: [L12_MQT_Grid_Match_Slack_Bus_V0.pdf](L12_MQT_Grid_Match_Slack_Bus_V0.pdf).

## 1. Symptom

- Robin's MQT runs of 12-03 missed PSCAD on the small voltage disturbance (SVD) by about 11 MVAr RMS of POC Q, with
  the engineer's 08.06 REEC set and with the study's tuned set alike (L10 §5c: "SVD 10.8 → 11.1, unchanged").
- The REEC auto-tuner, run on that MQT run, refused to tune: "the grid voltage doesn't overlay PSCAD's on 5_1_3_svd
  (slack V RMS 0.0045 p.u.), 5_1_5_hvrt (0.0042), 5_1_8_lfrt (0.0018)".

## 2. Diagnosis (the reusable method)

1. **Compare the grid voltage before any P or Q.** Put the app's slack bus voltage (where the MQT step plays its
   source) over PSCAD's POI voltage (`fig_grid_fix.png`, top row). On SVD the app sat at 1.0000 before the step and
   went to 1.0200; PSCAD sat at 0.9954 and went to 1.0153. Every REEC comparison on top of that is bending the model
   to cover a grid difference (L10 §2.1).
2. **Read how PSCAD plays the profile.** Its source scales the profile by the pre-event voltage: 0.9954 × 1.02 =
   1.0153, 1.0043 × 1.19 = 1.195 on HVRT (L10 §2.1, Verified against the .psout).
3. **Read how the app played it.** `prc.suite.write_profile` wrote a profile's voltages as absolute p.u.; only the
   1.0 rows became V0 (the slack's source voltage). And the 12-03 run had **SCR at = Line off MPT HV**: SCR 1000 put on
   the POI-POC line, so the POI sat at the POC's 1.0 instead of PSCAD's 0.9954. Two differences, both in the grid.
4. **Test the fix before building it**, with the app unchanged: Build Cases with SCR at the slack generator (the
   line kept), then an MQT run whose voltage tests got edited rows × each case's V0. The slack bus overlaid PSCAD's
   POI to 0.0002-0.0005 p.u. (Verified, `test_v0_fix.py`).
5. **Check the right bus.** The slack bus voltage behind a stiff source is the grid's, whatever the plant does; the
   POC voltage moves with the plant's Q through the line. On HVRT the 08.06 set and the tuned set give the same slack
   bus voltage but different POC voltages (`fig_slack_vs_poc.png`; on the study-grid copy the 08.06 set's HVRT POC was
   0.0023 p.u. off PSCAD, its POI 0.0003). A POC check would block exactly the models that need tuning.

## 3. Root cause

The app's MQT grid wasn't PSCAD's: (a) voltage profiles in absolute p.u. where PSCAD plays them in p.u. of V0, and
(b) the SCR on the POI-POC line, which removed the line drop and moved the operating point (POI 1.0 vs 0.9954). Not a
REEC problem: with the 08.06 set unchanged, fixing the grid alone took SVD from 3.0 % to 0.29 % of MFO.

## 4. Fix procedure

- **Engineer's decision (2026-12-10):** every region's MQT voltage test plays its voltages × V0 (built:
  `MOD_PSSE\04_GUI_V1\engine\mqt\suite.scale_v0`; the V0 rows stay V0; frequency tests unchanged, their PLBVF1 plays
  frequency only), and a run meant to match PSCAD uses **SCR at = Slack generator** (the Build Cases window).
- **Then compare or tune.** The auto-tuner checks it on every fit test before it tunes: slack bus vs PSCAD POI, RMS
  ≤ 0.001 p.u. (engineer OK 2026-12-10), else "not tuned", naming the tests. A file with no POI V: POC against POC.
- MQT runs before 2026-12-10 played absolute voltages, so re-running an old voltage test won't reproduce it exactly.

## 5. Worked example (Robin, scores = RMS of PSS®E − PSCAD over the test, % of 400 MW)

Three runs of the app's MQT, all from `01_MODELS\20261204_archive\Robin_SCR3_SAV.sav`:
- **before:** `_runs\20261203_123541_mqt_Robin_SCR3_SAV` (08.06 DYR, SCR 1000 on the line, absolute voltages)
- **after:** `_runs\_reec_tune_engine\v0code_mqt` (08.06 DYR, SCR 1000 at the slack generator, voltages × V0;
  cases `_se_cases\Robin_SCR3_SAV_*_2_SCR1000.sav`)
- **tuned:** `_runs\_reec_tune_engine\v0code_tuned_mqt` (as after, with the auto-tuner's REECC1 values written into a
  copy of the 08.06 DYR; the run scores exactly what the tuner predicted in memory)

| Test | Scored on | Slack V vs PSCAD POI (p.u.) before → after | before | after | tuned |
|---|---|---|---|---|---|
| SVD (fit) | Q | 0.0045 → 0.0003 | 2.996 | 0.289 | 0.295 |
| HVRT (fit) | Q | 0.0042 → 0.0002 | 9.494 | 9.174 | **2.046** |
| LFRT (fit) | P | 0.0018 → 0.0005 | 0.637 | 0.635 | **0.496** |
| SFD up, headroom (check) | P | 0.0027 → 0.0006 | 0.276 | 0.278 | **0.087** |
| SFD down, headroom (check) | P | 0.0041 → 0.0023 | 5.240 | 5.239 | 5.232 |
| HFRT (check) | P | 0.0043 → 0.0070 | 0.684 | 0.688 | **0.203** |
| LVRT (check) | Q | 0.0104 → 0.0011 | 8.631 | 8.285 | 9.674 |

![The grid fix with the same REEC set](L12_figures/fig_grid_fix.png)

*Top: slack bus (app) against PSCAD's POI. Orange, before: absolute 1.02 / 0.98 steps from 1.0; blue, after: ×
V0, on PSCAD. Bottom: POC Q with the same 08.06 REEC set. The grid alone puts SVD on PSCAD; HVRT stays off, which is
REEC (the HVRT race, L10 §3).*

![Slack bus vs POC](L12_figures/fig_slack_vs_poc.png)

*HVRT after the fix. Left: the slack bus is the same for both REEC sets and on PSCAD's POI. Right: the POC voltage
depends on the set (the 08.06 set holds 1.19, the tuned one follows PSCAD down to 1.18). Check the slack bus.*

**The tuner working**, on the "after" run from the 08.06 set: setup check (each step's trial = its `results.csv`
to 4e-12 % of MFO), grid check passed, then the voltage loop (SVD + HVRT on Q) before Tpord (LFRT on P), L10 §4.
162 trials, 1.7 min, "use the tuned set": Kqp 3 → 2.61, Kqi 10 → 0.71, Kvp 0.1 → 0.89, Kvi 8 → 9.16, Trv 0.01 → 0.028,
Tpord 0.01 → 0.038 s.

![Tuner progress](L12_figures/fig_tuner_progress.png)

*Voltage joint score (SVD + HVRT summed, 1 = the provided set): the coarse scan finds the basin (0.32), the
Levenberg-Marquardt steps finish it (0.25).*

![Fit tests](L12_figures/fig_tuner_fit.png)

*Fit tests. SVD stays on PSCAD; HVRT now absorbs to −350 MVAr like PSCAD instead of freezing at −200 (the race won);
on LFRT the 08.06 set's P rises ahead of PSCAD and Tpord 0.038 s puts it on PSCAD.*

![Check tests](L12_figures/fig_tuner_checks.png)

*Check tests (not fitted). SFD up and HFRT follow; LVRT's partial dips get worse: the Kvp conflict (L10 §5b, LVRT
wants Kvp near 0, HVRT wants it high), structural, shown not hidden.*

## 6. Checklist

- Slack bus voltage over PSCAD's POI voltage first, on every test you'll compare: pre-event level and step size. Not
  the POC (it moves with the plant's Q).
- MQT run meant to match PSCAD: SCR at = Slack generator; voltage profiles × V0 (the app does this since 2026-12-10).
- PSCAD's pre-event POI voltage should match the case's V0 (Robin: 0.9954 vs 0.9955); if not, rebuild the case at
  PSCAD's operating point.
- Only then look at P and Q, and only then tune (the auto-tuner refuses above 0.001 p.u. RMS).

## 7. Open questions

- **HFRT: PSCAD's POI isn't stiff to P.** Its POI voltage peaks at 1.033 p.u. during the 61.8 Hz ramp and settles
  0.005 p.u. higher as P falls 280 MW; the app's slack stays at V0 (slack check 0.0070 p.u., a check test only).
  Estimate: PSCAD's frequency tests drive a source with impedance. LFRT (fit) passes at 0.0005.
- SFD down misses by 5.2 % before and after (PSS®E P 242 MW vs PSCAD 200 MW in the 59.97 Hz part): not REEC, not the
  grid; Estimate: a frequency deadband PSCAD has and REPCA1 doesn't.
- The PSLF app's MQT (CAISO) still plays absolute voltages (`MOD_COMMON\PARITY.md`).
