# L11: LVRT lead, P climbs after every dip — PPC P windup latched by a REEC sitting below Vdip

Taught 2026-12-07 on SunStreams4 (PSLF, PV + BESS: 2 × regc_a/reec_a PV, 2 × regc_a/reec_c BESS, one repc_b at POC
1800, monitored branch 1800 → 1998). PRC-029-1 suite `02_WRK_DIR\_runs\20261206_001223_prc029_SunStreams4_SAV`.

## 1. Symptom

- LVRT **lead**: after each dip the POC P comes back higher and stays there (300 → 306 → 324 → 341 → 376 MW), while
  POC Q goes more negative (−98 → −128 MVAr). Values are flat between dips.
- LVRT **lag**: the same overshoot (up to 384 MW), but P decays back toward 300 MW over ~45 s.
- HVRT lead / lag: no drift.
- Units plot: all the extra P is the BESS; the PV units stay flat.

## 2. Diagnosis (the reusable part)

1. **Which units carry the change** (units plot / `g<bus>_<id>_p`). Here only the BESS: 86 → 89 → 99 → 107 → 125 MW.
2. **What the units do during the dip.** BESS P ≈ 0 even in the 0.5 / 0.7 p.u. dips: regc_a LVPL is on
   (`lvplsw 1`, `zerox 0.79`, `brkpt 0.80`), so active current is limited to 0 below 0.79 p.u. at the terminal
   (BESS terminals: 0.60 / 0.70 in those dips). PV has `lvplsw 0` and keeps its P.
3. **What the plant controller does with that.** repc_b P loop (`frqflg 1`, `kpg 0.001`, `kig 0.1`, `pmax/pmin ±3`,
   `femax/femin ±999`) has **no freeze** on the P path: plant P falls 300 → 130 MW, the integrator winds up, and
   `Pext` climbs during the dip (0.11, 0.43, 0.71, 1.33 p.u. on 100 MVA at each recovery). Each unit gets
   Kz × Pext × MVA base: 0.29 × 100 × 1.33 = 38.5 MW → BESS 86.2 + 38.5 = 124.7 MW, exactly what it settles at.
   That is the overshoot in both lead and lag. `kig 0.1` makes it unwind slowly (lag: ~45 s).
4. **Why lead never unwinds: terminal voltage vs REEC Vdip.** BESS `vt` in the lead case = **0.889 / 0.882 p.u.**,
   below reec_c **`vdip` 0.9** (lag: 0.94 / 0.98). reec_c is in voltage-dip mode for the whole run, so its P order
   (`Pord`) is frozen. It only updates during the recovery spike, when `vt` is briefly above 0.9; it catches the
   wound-up Pref there and freezes again when `vt` settles back to 0.89. `Pext` keeps unwinding (−1.27 by 100 s)
   but the BESS can't follow, so P ratchets up. Only the PV moves (down, once `Pext` goes negative).
5. **Q follows P**: more P through the MPTs and collector means more I²X absorbed, so POC Q falls as P rises. In the
   lag case Q dips with the P overshoot and recovers with it.

## 3. Root cause

Two model effects stacked: (a) the PPC P integrator winds up during any dip that removes P (no P-path freeze in
repc_b, LVPL drops the BESS to 0); (b) in the lead case the BESS terminals sit below REEC Vdip before any fault, so the
REEC is "in a dip" all the time and its frozen P order latches the windup. Same family as L01 (latched above Vup in
the lag case), on the other threshold.

## 4. Fix procedure / what to check

- **Pre-fault terminal voltage must sit between REEC Vdip and Vup in every case** (lead and lag). Check
  `g<bus>_<id>_v` at t = 0 against the reec `vdip` / `vup`. A lead case below Vdip is not a valid starting point.
- Raise the BESS terminal voltage in the lead case (MPT / GSU taps; the run's `tap_issues` note says the MPT LTC has a
  0.9..1.1 band, so it never moves), or question the `vdip` 0.9 with the model owner when the plant really runs at
  0.89 p.u. at full lead.
- Experiment (verified, scratch copy): reec_c `vdip` 0.9 → 0.85, same lead case and profile: BESS P unwinds
  (124.5 MW at 55 s → 89.2 MW at 99 s), POC P ends at 306 MW like the lag case, Q back to −96 MVAr. The overshoot to
  ~380 MW stays: that part is the repc_b windup.
- The windup itself is the model as given (repc_b has no P freeze; `kig` sets how fast it unwinds). Report it, don't
  tune it away.

## 5. Checklist

- [ ] P / Q drift after dips? Units plot: which units carry it?
- [ ] Unit P during the dip: LVPL (`lvplsw`, `zerox`, `brkpt`) or `lvpnt0/1` taking it to 0?
- [ ] `Pext` (repc_b channel) rising during the dip = PPC windup.
- [ ] Unit `vt` at t = 0 vs REEC `vdip` / `vup`, in lead and lag.
- [ ] Unit `vt` after a long HVRT hold returns, too (the PPC has moved Q a long way by then).

## 6. Follow-up run (2026-12-07, `_runs\20261207_212530_prc029_SunStreams4_SAV`)

Changes by the engineer: BESS regc_a `lvplsw` 0, all `lhvrt` records commented out, POC lead / lag 1.05 / 0.95 p.u.

**LVRT (verified):** the ratchet is gone. BESS lead `vt` is now 0.928 / 0.904 (> `vdip` 0.9, but 802 by only 0.004).
Lead and lag now look alike: P overshoots to ~320 MW after the 0.25 p.u. dip (`Pext` 0.35) and decays to 301 MW by
100 s. Plant P still drops in the deep dips (reactive current priority squeezes Ip; PV P ≈ 0 at 0.25 p.u.), so
repc_b still winds up. Unwind τ = 1 / (`kig` × ΣKz of the units that can move) = 1 / (0.1 × 0.58) ≈ 17 s (PV is at its
70.9 MW ceiling, only the BESS move): `Pext` 0.188 → 0.059 from 60 to 80 s, e^(−20/17) = 0.31. Q follows P (I²X).

**HVRT Q drift (verified):** the profile holds 1.10 p.u. from 150 to 1950 s through the playback, a stiff source, so
the plant's Q can't move the voltage. repc_b (`refflg` 1, droop `kc` 0.0487 on 100 MVA, `emax/emin` ±0.0005, `ki`
1.95) sees V above Vref and ramps Q down at `ki` × `emin` = 0.000975 p.u./s ≈ 0.1 MVAr/s (measured 0.095 per unit of
Kw). It stops at:
- lead: the droop target. Vref = 1.0502 + 0.0487 × (−1.000) = 1.0015; at the plateau 1.0956 + 0.0487 × (−1.889) =
  1.0036, which is Vref + `dbd` 0.00202. POC Q −100 → −189 MVAr.
- lag: repc_b `qmin` −0.986 (BESS ΔQ = 0.29 × 100 × 0.986 = 28.6 MVAr, exact). The PV terminals sit at 1.14–1.15 >
  reec_a `vup` 1.1 for the whole hold, so PV Q follows `kqv` × (`vref0` − vt), not the PPC (it rises while the BESS
  falls). With the commented-out PV `lhvrt` (`dvtrp1` 0.11 for 10 s) that would be a trip.
- After the return at 1950 s the BESS `vt` is 0.857 (lead) / 0.884 (lag), below `vdip` 0.9: reec_c is frozen and only the
  PV bring Q back, at ΣKw 0.42 × 0.1 ≈ 0.04 MVAr/s, so Q hasn't recovered by 2700 s. That's the §2 step 4 latch on the Q side.

**HVRT, POC 1.00 lead / lag, repc_b `qmax` 0 / `qmin` −1.972, t_stop 3200 s (verified,
`_runs\20261208_102627_prc029_SunStreams4_SAV`):**
- Lead: BESS `vt` 0.895 / 0.882 at t = 0 (< `vdip`). The hold winds Q down to the droop target (−287 MVAr =
  (Vref + `dbd` − V) / `kc`). On the return all four units drop below 0.9 (BESS 0.80, PV 0.88), every REEC freezes and
  POC Q stays at −266.6 MVAr to the end of the run. The PPC is still ramping, but no unit follows it.
- Lag, the kick down on the return (−47.6 → −91.8 MVAr): PV 702 sat at `vt` 1.118–1.15 > `vup` 1.1 through the hold, parked
  at +31 MVAr and not following the PPC. On the return it leaves the high-voltage mode and jumps to the wound-down PPC
  order (−3.5 MVAr, the same as 902): −34.7 MVAr. Less charging at 1.0 p.u. gives about −12 MVAr more.
- Lag recovery after that is `emax`-limited (~0.08 MVAr/s): it takes about as long to come back as it took to wind down, so
  it was only at +7 MVAr of 96 by 3200 s. BESS 802 was still frozen below `vdip` (0.871).

**Root cause in the SAV and the fix (verified, scratch, 2026-12-08):**
- BESS GSUs 601-602 / 801-802 have `Vnoms` 0.63 kV on a 0.69 kV bus (the PV GSU value), so the BESS terminals sit 8.7 %
  low (0.63 / 0.69 = 0.913). MPT 1820-1822-1821 is an LTC with a 0.9..1.1 band, so its tap never moves and string T2
  sits 0.013 low in lead and 0.04 high in lag compared with string T1 (band 0.98..1.02).
- Fix B = BESS GSU `Vnoms` 0.69 and the 1820 band 0.98..1.02. All four terminals then sit at 0.979–0.982 (lead) and
  1.034–1.035 (lag) at POC 1.00; before, they were 0.882–0.983 and 0.942–1.073.
- HVRT on B: lead with the lead DYD (`qmax` 1.972 / `qmin` 0; the DYD's limits are absolute, so lead and lag each need
  their own) has no drift and returns to −98.78 MVAr exactly. Lag with `emax` ±0.5 is back to 94.2 of 98.2 MVAr
  ~50 s after the return (the same 4 MVAr deadband offset as after the 50 s spike, L09). Lag with `emax` ±0.0005 is
  still recovering at 3200 s.
- Still open: in the lag hold all terminals are at 1.125 > `vup` (Q frozen at 103.5 MVAr, then the kick to −72 on the
  return). It needs the lag terminals ≤ ~1.0 at POC 1.0, i.e. the GSU taps ~4 % up. A try with 1.025 on all four
  GSUs gave a strange SE split (BESS −57 / PV +41 MVAr in lead, lag not converged); not resolved.

**HVRT lag at POC 0.95 (`_runs\20261208_161531_prc029_SunStreams4_SAV`, verified in scratch 2026-12-08):**
- The SAV had `Vnoms` 0.69 on 801-802 only. 601-602 was still 0.63, so 602 sat at 0.937 (others 1.027). After the
  return 602 was at 0.838 < `vdip` and frozen at −7.3 MVAr for the rest of the run. The lag DYD was still at `emax`
  ±0.0005, so the other units only reached +10.6 of 98 MVAr by 3200 s.
- A hold from 0.95 to 1.10 is a +0.15 p.u. step: 802 / 902 / 702 sat at 1.15 > `vup` and were frozen, so only 602
  followed the PPC. On the return the frozen units jump to the PPC's wound-down order (−86 MVAr).
- Scratch results (Q pre-disturbance 98.2 MVAr):

  | Variant | Q at 2000 s | Q at 3200 s |
  |---|---|---|
  | Your run | −83 | +11 |
  | 601-602 fixed, `emax` ±0.0005 | −81 | +49 |
  | 601-602 fixed, `emax` ±0.5 | +92 | +94.2 (L09 deadband offset) |
  | Also all GSU `Tapp` 1.05 | −38, stuck | −38, stuck |

  With `Tapp` 1.05 the hold terminals are still 1.108–1.111 (> `vup`), and on the return every unit is at 0.897–0.899
  (< `vdip`), in lead too. The [`vdip`, `vup`] window is 0.2 wide and can't hold a +0.15 step plus the drop on the
  return, so the lag hold above `vup` and the kick on the return stay. The 601-602 fix with `emax` ±0.5 recovers in ~50 s.
- Also seen with 601-602 fixed (any `emax`): P dips to 251 MW on the return and is back by ~2000 s. Explained in the
  next block.

**The drop on the return, explained (run `20261208_162311`, 601-602 fixed, `emax` still ±0.0005; channels):**
- In the hold all four units are at `vt` 1.15 > `vup`, so every REEC sits in its voltage-dip state with Q and P
  frozen (`iqcm` / `ipcm` flat). The repc_b keeps integrating against them, with nothing following and a stiff
  source that never moves:
  - Q: repc_b channel `Wext` (it behaves as Qext) goes 0 → −1.9075 p.u. by 1950 s (`emin`-limited ramp; droop target
    −2.1 is past `qmin` −1.972).
  - P: POC P 300.3 against Pref ~300 is a 0.3 MW error with no P deadband. × `kig` 0.1 × 1800 s gives `Pext` −0.553.
- On the return all four leave the dip state at once and jump to the wound-up orders. PV ΔQ = 0.21 × 100 × −1.905 =
  −40 MVAr (measured −40.0). BESS P = 86.3 + 0.29 × 100 × −0.553 = 70.3 MW (measured 69.9). PV P = 71 − 11.6 = 59.4 MW
  (59.1). POC Q +69 → −81 MVAr, P 300 → 244 MW.
- P recovers with τ = 1 / (`kig` × ΣKz) = 10 s (`Pext` −0.55 → −0.01 by 1990 s). Q recovers at the `emax` rate,
  ~0.1 MVAr/s.
- The PPC had already asked for this by the end of the hold. The frozen units hid it until the return, so it shows up
  there as a step. repc_b has no high-voltage freeze (`vfrz` only acts below 0.9), so no parameter stops the windup
  while the units sit above `vup`.

**PV trips in the lag hold (run `20261209_093143`, lag only, POC 0.947; verified in scratch 2026-12-09):**
- Both PV units trip at 160.0 s on `lhvrt` `dvtrp3` 0.12 / `dttrp3` 10 s: `vt` 1.1504 from 150 s on. The BESS
  `lhvrt` at 1.11 has `dttrp3` 6550 s, so the BESS stay on.
- Why 1.15 at POC 1.10: reec_a freezes the lag Q (`iqcm` 0.217) above `vup`, and the only absorption is the
  voltage-dip injection, `iqij` = −`kqv` × (`vt` − 1.10) = −2 × 0.0504 = −0.101. `dbd2` 0.05 instead of 0.10 changed
  nothing, so in this PSLF reec_a the injection starts at 1.10 (`vup`), not at `vref0` + `dbd2`.
- Scratch (lag DYD, HVRT):

  | Variant | PV `vt` in the hold | PV trip |
  |---|---|---|
  | As run | 1.150 | yes |
  | Lag case at POC 1.00 (LTC goes to 1.04375) | 1.125 | yes |
  | PV reec_a `dbd2` 0.05 | 1.150 | yes |
  | PV reec_a `kqv` 4 | 1.140 | yes |
  | PV GSUs 701-702 / 901-902 `Tapp` 1.025 | 1.137 | yes |
  | PV GSUs `Tapp` 1.05 | 1.111 | no |
  | PV `lhvrt` `dttrp3` 6550 s (as the BESS) | 1.150 | no |

- PV GSU 1.05: no trip, and the lead case (lead DYD) is unchanged: HVRT and LVRT return to −98.8 MVAr. But on the
  lag return the PVs land at `vt` 0.884 < `vdip` and stay frozen, with POC P 286 MW and Q −60 MVAr to the end.
- PV trip time 6550 s: rides through. The return is the windup drop above (Q −81 MVAr, P back to 299 MW by 1990 s);
  Q climbs at the `emax` rate (±0.0005 in the lag DYD).
- Lesson: the binding limit is the inverter HV trip at the terminals, 0.05 p.u. above the POC because the lag Q is
  frozen in the hold. Taps and test conditions move the terminals by about 0.04 p.u. at most. The real fix is a
  protection setting the inverter can actually hold, confirmed with the OEM and then put in the model.
