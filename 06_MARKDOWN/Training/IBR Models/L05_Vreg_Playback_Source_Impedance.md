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
- In the PSLF Test Runner (since 2026-10-29): tie-line X default **0.0005** p.u. per line (`settings.TIE_X`), and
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
