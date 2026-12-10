# L05: Vreg playback — the source impedance sets the final Q

Taught 2026-10-29 on Shallow Basket (PSLF, repc_d, Vreg DN 352 → 347 kV played back through the grid gencls).
The rule is general: it holds for any plant-controller droop test played back from a source behind an impedance,
in PSLF or PSS®E.

## 1. Symptom

- The same plant and play-in gave two different final Q values: a standalone comparison run settled at
  +14.75 MVAr (13.80 → 28.55, measured about 28.5), the GUI run at +13.47 MVAr (13.70 → 27.17).
- Setting the repc_d deadband to 0 did not close the gap.

## 2. Diagnosis (the reusable part)

1. **Compare the POC voltage change, not just Q.** Same grid step (−0.0142 p.u.) in both, but the POC moved
   −0.0140 p.u. in one and −0.0128 p.u. in the other.
2. **Check the plant controller's droop against it.** repc_d `kc` 0.217 on its `mvab` 229.05 MVA:
   ΔQ = ΔV_POC / kc × mvab.
   - 0.0140 / 0.217 × 229.05 = 14.8 MVAr (matches the first run)
   - 0.0128 / 0.217 × 229.05 = 13.5 MVAr (matches the second)

   So the plant model behaved the same; the POC voltage differed.
3. **Add up the impedance between the playback source and the POC** in each setup:

   | | Standalone run | GUI run |
   |---|---|---|
   | Lines POC → grid | x 0.0009 + 0.0005 = 0.0014 p.u. (the SAV's own) | tool tie-line X 0.005 × 2 = 0.010 p.u. |
   | Grid gencls internal | lppd 0.001 on 9999 MVA (~0.00001 p.u. on 100 MVA) | lppd 1.0, ra 0.017 on 100000 MVA (~0.001 p.u.) |

4. **Check the size of the effect:** the extra ~13.5 MVAr through ~0.011 p.u. raises the POC by about
   0.135 × 0.011 ≈ 0.0015 p.u., and 0.0142 − 0.0015 ≈ 0.0128. It matches.

## 3. Root cause

The playback holds the **source** voltage, not the POC. The plant's own Q change flows through the impedance between
them and pushes the POC back against the step: ΔV_POC = ΔV_source − ΔQ·X_src. With the droop this gives
(all on one MVA base)

    ΔQ = (ΔV_source − dbd) / (Kc + X_src)

the same formula as the REPC droop in L03 §6, with X_src as the "Xs". A source impedance that is not small next to
Kc (here Kc = 0.217 × 100 / 229.05 = 0.095 p.u. on 100 MVA) shrinks the final Q. Here X_src 0.011 cost 9 % of the
response.

## 4. Fix procedure

- Make X_src small next to Kc: stiffen the tie lines (low X) **and** make the gencls internal impedance (lppd) small.
- In the PSLF Test Runner (since 2026-10-29): tie-line X default **0.0005** p.u. (`settings.TIE_X`; PSS®E 0.0008) — since 2026-11-13 the **total** from
  the POC to the slack, split over the lines in series (before, every line got it: Swift Air's two lines made 0.0016), and
  **Override gencls lppd** (Vreg, ticked by default, 0.0001 on the gencls MVA base) writes that value into the new
  playback gencls. A remembered form value overrides the default; check the form, not the default.
- Don't untick tie-line stiffening to "use the case as is": the SAV's own line to the slack can be large
  (here 70005–39560 x 0.071).
- Then the remaining differences are the plant's: repc_d `ki` sets the speed (6.3 rose fast with no overshoot,
  2.3 was slow), and the deadband takes `dbd` off the step.

## 5. Worked example (verified, scratch, current DYD with deadband 0, Excel playback, POC at 38 s)

| Setup | POC ΔV | POC Q |
|---|---|---|
| tie X 0.005, lppd 1.0 (the GUI run) | −0.0127 | 13.71 → 27.20 |
| tie X 0.005, lppd 0.0001 | −0.0129 | 13.71 → 27.32 |
| tie X 0.0007, lppd 0.0001 | −0.0140 | 13.78 → **28.57** |

lppd alone was worth about 0.1 MVAr here, because this gencls was on 100000 MVA. Tie X did the rest.

## 6. Checklist

- [ ] Model final Q off in a Vreg test? Compare the POC ΔV with the source ΔV first.
- [ ] Check ΔQ ≈ ΔV_POC / Kc × MVA base. If it holds, the plant is fine and the network is the gap.
- [ ] Add up X between source and POC (tie lines, gencls lppd on its MVA base). Keep it well under Kc.
- [ ] Check the remembered form values (tie X), not only the defaults.

## 7. Open questions

- Neither setup reproduces the measured overshoot to about 30 MVAr: a tuning question, not a grid-setup one.

## 8. Extension: the source impedance also sets the starting value (PSS®E, 2026-11-03)

Taught on Mammoth Solar (PSS®E 36.6, MQT PJM tests played back with PLBVF1 at the slack).

**Symptom.** The flat run, bump test and frequency tests started on the solved case. Every voltage playback (volt
step up / down, HVRT, LVRT) started off it: POC 1.013 p.u. / 91.15 MW at t = 0 against 1.002 / 90.18. The slack bus
jumped to 1.0107 p.u. though the `.plb` played V0 = 1.0, the solved slack bus voltage.

**Diagnosis.** (1) Only voltage playback moved, so the frequency path and the plant were fine. (2) The slack machine's
ZSORCE was 0.2004 + j1.002 p.u. on 272.9 MVA, where Rockland's and Scatter Wash's were about j1e-5 to j1e-4. Those
cases had matched. (3) |V + ZSORCE · I| for the solved slack was 0.9906 p.u., about 0.01 below the bus voltage. That
matched the jump.

**Root cause.** PLBVF1 plays the voltage behind the slack machine's ZSORCE, the same way §3 says for the gencls
source. A profile that starts at the solved bus voltage moves the source by about ZSORCE · I at t = 0. The IBR Test
Tool has the same jump, hidden until its profile's first row at 10 s.

**Fix (in the PSS®E app).** V0 = |V_slack + ZSORCE · I_slack| from the solved case (`engine/playback.slack_source_v`),
for MQT, PRC and Vreg. The log shows both values when they differ. Verified: Mammoth's voltage tests, Vreg and PRC
HVRT now start at 1.002 / 90.18 / 0.24 MVAr, flat before the step. Scatter Wash still gets V0 = 1.0000.

**Checklist.**
- [ ] A playback run starts off its flat run? Compare the slack bus voltage at t = 0+ with the `.plb`'s first sample.
- [ ] Read the slack machine's ZSORCE (`macdt2 ... 'ZSORCE'`, machine base). If it isn't tiny, the profile has to
      start at the source voltage, not the bus voltage.

## 9. Extension: setting a grid strength (SCR) with the source impedance (PSS®E, 2026-11-03)

Taught on the MQT SCR test (MISO 5.1.10, Mammoth Solar), from PJM's *Dynamic Model Development Guidelines*
(`MOD_PSSE\05_DOCS\ISOs\2024NOV_PJM`, §7 and §10.4).

**How PJM sets SCR.** A single machine infinite bus: the swing generator sits at the POI, its MBASE = 3 × MFO ×
V_sched and its R / X source from Table 8 (X/R 5, |Z| = V_sched² on MBASE), which gives SCR 3. So the grid strength
is the slack machine's ZSORCE **on its own MBASE**. **Verified**: Mammoth's slack (0.2004 + j1.002 on 272.9 MVA) is
Table 8's 138 kV row, MFO 90 MW. That is the ZSORCE §8 found.

**Pitfall (IBR Test Tool).** It worked out X = 100 / (MFO × SCR) on the 100 MVA system base and wrote it into ZSORCE,
which is on the machine's base: on Mammoth every SCR came out 2.7 times weaker (its "SCR 3" was about 1.1).

**Method.** ZSORCE = MBASE / (MFO × SCR) on the slack's MBASE, split at the X/R. Set the first value before V0 is
worked out behind it (§8), then change it at each step with `machine_chng_4`. **Verified**: PSS®E uses a mid-run
ZSORCE change without a re-factorisation (same settled response with and without `fact` / `tysl`); ierr −1 from
`machine_chng_4` is warnings only. Mammoth held through SCR 1.5 and went into a sustained oscillation at SCR 1.

**Checklist.**
- [ ] ZSORCE on the slack's MBASE, never on the system base.
- [ ] Is the slack at the POI? Lines or transformers between add impedance, so the plant sees a lower SCR.
- [ ] The source voltage behind the new ZSORCE is V0 (§8): set the first SCR before working out V0.
