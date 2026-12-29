# Power Systems Training Guide

Lessons from debugging real runs with the engineer: how to find why a plant tripped or misbehaved, and how to fix
the case. Written so the method can be repeated on the next plant, not just this one.

This guide lives in `MOD_COMMON\markdowns\Training\` (moved from `MOD_PSSE\markdowns\Training\` on 2026-10-29)
because it is shared: anything general learned in either app (PSLF or PSS®E) goes here. Each lesson says at the top
which simulator and plant it was taught on. Paths inside a lesson (`02_WRK_DIR\...`, `05_DOCS\...`, `04_GUI_*\...`) are
in that app's repo (`MOD_PSLF` or `MOD_PSSE`) unless they name the repo.

## How it is organized

- Two folders: `IBR Models\` (debugging lessons, below) and `Non-IBR Models\` (synchronous-machine models, see
    [Non-IBR models](#non-ibr-models)).
- One lesson per file, `L<nn>_<topic>.md`, numbered in the order taught. A lesson can be extended when the same
  topic comes up again; a new kind of problem gets a new lesson.
- Every lesson has the same sections:
  1. **Symptom**: what the run showed.
  2. **Diagnosis**: the steps taken, in order, with what each one showed. This is the part to reuse.
  3. **Root cause**.
  4. **Fix procedure**: the engineer's method, then any refinement (marked as such).
  5. **Worked example**: the actual numbers and run folders.
  6. **Checklist**: the short version for next time.
  7. **Open questions**: things not settled yet. Answers go back into the lesson.
- **Verified** = checked in this session against a run or a document. **Estimate** = reasoned or fitted, still to be
  checked by a run. Keep the two apart.
- Code is not changed from these lessons unless the engineer asks; a lesson can list what tooling would help.

## Lessons (IBR Models)

| # | Lesson | Topic |
|---|---|---|
| 1 | [L01_LVRT_Trip_REEC_Vup_Latch.md](IBR%20Models/L01_LVRT_Trip_REEC_Vup_Latch.md) | LVRT lag trip: inverter latched above REEC Vup after the fault; fix with the MPT tap (LVRT lag tap guard), then the lag case's POC voltage; why the IBR Test Tool passed (profile recovery edge) |
| 2 | [L02_MPT_Tap_Auto_Adjust.md](IBR%20Models/L02_MPT_Tap_Auto_Adjust.md) | When PSS®E auto-adjusts an MPT tap in a load flow (band, tap option, limits) and when it doesn't |
| 3 | [L03_REEC_Flags_and_Gains.md](IBR%20Models/L03_REEC_Flags_and_Gains.md) | What REEC VFlag / QFlag / PfFlag and Kqp, Kqi, Kvp, Kvi do (REGCA1, REECA1, REECC1, REPCA1, PLNTB1, REPCC), by hypothesis and experiment on Swift Air, Rockland, E4 and Gemini. Readable version with the Swift Air plots: [L03_REEC_Flags_and_Gains.pdf](IBR%20Models/L03_REEC_Flags_and_Gains.pdf) (the PDF predates the Shallow Basket PSLF reec_a section) |
| 4 | [L04_PSLF_gencls_Playback_Record.md](IBR%20Models/L04_PSLF_gencls_Playback_Record.md) | PSLF: grid never moved, "Unable to open playback file 999."; gencls reads by position (file = 8th value), so `rcomp` / `xcomp` / `accel` shift it; write a new record instead of editing; check `term.log` |
| 5 | [L05_Vreg_Playback_Source_Impedance.md](IBR%20Models/L05_Vreg_Playback_Source_Impedance.md) | Vreg final Q too small: playback holds the source, not the POC; ΔQ = (ΔV − dbd)/(Kc + X_src); keep tie-line X and gencls lppd well under Kc. §8 (PSS®E, Mammoth Solar): PLBVF1 plays the voltage behind the slack's ZSORCE, so V0 = |V + ZSORCE · I| or the run starts with a step. §9: setting SCR with the slack ZSORCE on its own MBASE (PJM DMDG 10.4) |
| 6 | [L06_POC_Channels_Monitored_Branch.md](IBR%20Models/L06_POC_Channels_Monitored_Branch.md) | POC P / Q missing because the plant controller monitors its own terminals; plot a chosen branch instead (PSLF PRC Plot from / to bus) |
| 7 | [L07_Single_Phase_Fault_Positive_Sequence.md](IBR%20Models/L07_Single_Phase_Fault_Positive_Sequence.md) | PSS®E: `dist_bus_fault_3` with the bolted default is a 3-phase fault (it applies its admittance as a balanced shunt); a real L-G fault is `dist_scmu_fault_3`, which needs sequence data in the SAV (`seqd_2` ierr 4 = none) |
| 8 | [L08_SE_Full_Lag_LTC_Hunting.md](IBR%20Models/L08_SE_Full_Lag_LTC_Hunting.md) | PSLF: SE full lag fails at iteration 2; one big Q correction made the LTC MPT hunt between two taps (the mismatch alternates); the point solves with taps fixed or in smaller steps; fix = ramp the Q correction (`Q_STEP`) |
| 9 | [L09_Bump_Test_Q_Offset_Deadband_Grid_Strength.md](IBR%20Models/L09_Bump_Test_Q_Offset_Deadband_Grid_Strength.md) | PSS®E, Swift Air: bump test Q settles off pre-fault and goes flat; REPCA1 integrator held by its voltage deadband (window ±dbd/(Kc + X_grid)); picked up only while the PI is out of saturation (REPCA1 states), so Kp up / Ki down shrink it, only dbd 0 removes it; set the slack from SC_MVA and X/R; with the real grid and dbd 0 Q returns in ~1.5 s (vs τ 58 s on an infinite bus). Builds on Bump_Test_Q_Offset_REPCA1.pdf |
| 10 | [L10_REEC_Tuning_to_PSCAD_MQT.md](IBR%20Models/L10_REEC_Tuning_to_PSCAD_MQT.md), readable version [L10_REEC_Tuning_to_PSCAD_MQT.pdf](IBR%20Models/L10_REEC_Tuning_to_PSCAD_MQT.pdf) | PSS®E, Robin ES (REECC1, MISO MQT vs PSCAD): match the grid first (PSCAD = stiff POI, V0 x profile); what Kqp / Kqi / Kvp / Kvi / Trv / Tpord do to each test's shape (Tp, Tiq dead at PfFlag 0 / QFlag 1); LVRT freezes the integrators so an LVRT-only fit overfits; the HVRT Vup race; Tpord from LFRT holds on HFRT; joint SVD + HVRT fit; LVRT residual is structural (Kqv / Vref0 / Kvp in the dip); auto-tune design: the voltage loop before Tpord, voltage tests on Q and frequency tests on P, test scores summed (PDF rebuilt 2026-12-10) |
| 11 | [L11_LVRT_Lead_P_Ratchet_PPC_Windup_REEC_Vdip.md](IBR%20Models/L11_LVRT_Lead_P_Ratchet_PPC_Windup_REEC_Vdip.md) | PSLF, SunStreams4: LVRT lead P climbs after every dip (to 376 MW) and Q falls; the repc_b P integrator winds up while LVPL holds the BESS at 0, and the BESS terminals sit at 0.89 < reec_c Vdip 0.9, so its frozen Pord latches the windup; the lag case overshoots and unwinds; vdip 0.85 test. §6: after the fix, HVRT Q ramps on the 1.10 p.u. hold (repc_b emin-limited integrator vs a stiff playback, stops at the kc droop or qmin) and the BESS stays below Vdip after the return; the windup drop on the return; PV lhvrt 1.12 p.u. / 10 s trip in the lag hold (terminals 0.05 above the POC: taps, kqv, POC V vs the trip setting) |
| 12 | [L12_MQT_Grid_Match_Slack_Bus_V0.md](IBR%20Models/L12_MQT_Grid_Match_Slack_Bus_V0.md), readable version [L12_MQT_Grid_Match_Slack_Bus_V0.pdf](IBR%20Models/L12_MQT_Grid_Match_Slack_Bus_V0.pdf) | PSS®E, Robin ES (MISO MQT vs PSCAD): match PSCAD's grid before comparing or tuning. Check the slack bus against PSCAD's POI, not the POC (it moves with the plant's Q); PSCAD plays profiles × V0, the app played them absolute and put the SCR on the POI-POC line (SVD 3.0 % → 0.29 % from the grid alone); the fix (× V0 in every region since 2026-12-10, SCR at the slack generator); the REEC auto-tuner on the fixed run with plots (HVRT 9.2 → 2.0 %, 1.7 min); PSCAD's HFRT POI isn't stiff to P |
| 13 | [L13_PPC_Tuning_to_Field_Data.md](IBR%20Models/L13_PPC_Tuning_to_Field_Data.md) | PSLF, repc_a / repc_d (PVS1, Shallow Basket, Bottleneck): fitting the plant controller to field MOD data; what to check before tuning, reading the slope (gains, rate limit or lag), realistic lag limits, final value first without droop, voltage loop before frequency |

Also in `IBR Models\`: [Bump_Test_Q_Offset_REPCA1.pdf](IBR%20Models/Bump_Test_Q_Offset_REPCA1.pdf) (why the offset forms; L09 continues it).

## Non-IBR models

Synchronous-machine models (PSLF), organized by model and by plant:

- **`<model>\<model>.md`**: what the model is, its block diagram, its parameters by function, how to read it, and
    a checklist. Written for any plant.
- **`<plant>\<plant>.md`**: a lesson on one plant. Its data and numbers for each model, simulations, how the
    models work together, and what to question. Its PDF is built from it and the model docs it uses.

| Model | Doc |
|---|---|
| genqec (generator) | [genqec.md](Non-IBR%20Models/genqec/genqec.md) |
| esac7c (exciter) | [esac7c.md](Non-IBR%20Models/esac7c/esac7c.md) |
| pss2c (stabilizer) | [pss2c.md](Non-IBR%20Models/pss2c/pss2c.md) |
| oel2c (over-excitation limiter) | [oel2c.md](Non-IBR%20Models/oel2c/oel2c.md) |
| uel2c (under-excitation limiter) | [uel2c.md](Non-IBR%20Models/uel2c/uel2c.md) |
| ggov3 (gas-turbine governor) | [ggov3.md](Non-IBR%20Models/ggov3/ggov3.md) |

| Plant | Lesson | Topic |
|---|---|---|
| Lead CTG1 / CTG2 | [Lead_CT_Units.md](Non-IBR%20Models/_Lead%20CT%20Units/Lead_CT_Units.md), readable version [Lead_CT_Units.pdf](Non-IBR%20Models/_Lead%20CT%20Units/Lead_CT_Units.pdf) | All six models on a gas-turbine unit, with PSLF runs: ggov3 70 MW load limit (81 MW transient), esac7c forcing and reactive droop, pss2c damping, oel2c inverse time (19.5 s), uel2c −19.2·Vt² MVAr; the case is an island in dynamics |

## Where to look (PSLF Test Runner)

| What | Where |
|---|---|
| PSLF messages on the DYD load (playback file, model errors) | `term.log` in the PSLF working folder, written live |
| Grid playback record | the run's `*_playback.dyd`: original gencls commented out, new one below it |
| POC and unit V / P / Q / f | `results.csv` |
| Model block diagrams and parameter slots | `MOD_PSLF\05_DOCS\PSLF Dynamic Models\PSLF Dynamics Data*.pdf` |

## Where to look (PSS®E Test Runner)

| What | Where |
|---|---|
| Relay pickup / trip messages | the step's `log.txt` (or `psse_report.txt` when quiet): "Pickup timer started", "Breaker timer timed out" |
| Relay settings | the DYR: `VTGTPAT` (voltage) / `FRQTPAT` (frequency) lines, numbered by instance (MINS) |
| POC and unit V / P / Q / f | `results.csv` (MW, MVAr, p.u., Hz) |
| Model internals | `channels.csv`: `<unit>_<model>_STATE<n>` / `_VAR<n>` for the REGC / REEC models, `REPCA1_STATE<n>` / `REPCA1_VAR<n>` for the plant controller (states since 2026-11-13; STATE3 = Q PI integrator); names in `channels.json` |
| Model block diagrams and STATE / VAR lists | `05_DOCS\PSSE Dynamic Models\Extracted\<MODEL>.pdf` |
| MPT tap data | the SE log ("MPT ... tap"), `meta.json` `mpt_taps`, or the SAV (winding RATIO / RMAX / RMIN / STEP) |
