# L04: PSLF gencls playback — why the grid never moved ("Unable to open playback file 999.")

Taught 2026-10-29 on Shallow Basket (PV + BESS, repc_d, PSLF; `MOD_PSLF\02_WRK_DIR\01_MODELS\20261029_ShallowBasket_DYD.dyd`,
grid gencls at bus 39560 "GRID"). Applies to any PSLF run that plays a voltage or frequency profile through gencls
(Vreg, Freg, feed forward, PRC).

## 1. Symptom

- A Vreg Up run (Excel profile `ShallowBasket_Vup.xlsx`, then again with a Step source) finished as OK, but the
  POC voltage stayed at 1.0346 p.u. for the whole run and the model Q stayed flat at −7.9 MVAr. The measured Q
  dropped to about −22.6 MVAr after the step.
- Changing the playback source (Excel vs Step) made no difference.

## 2. Diagnosis (the reusable part)

1. **Read PSLF's `term.log` from the DYD load**, not just the run log. It said:
   `WARNING - Unable to open playback file 999.` PSLF had read the `vbias` value (999.) as the file name.
2. **Read the slack's gencls record in the DYD.** This one had `"rcomp" 0.0`, `"xcomp" 0.0` and `"accel" 0.0`
   lines after h, d, ra and lppd. The older `SHALLOW_GFM_GEN_FLAT_*.dyd` files, which played back fine, had only
   h, d, ra and lppd.
3. **Bisect the record in a scratch PSLF folder** with the run's own `initialized.sav` and `vreg.txt`, running each
   version to 12 s (verified):

   | Record contents, in order | 8th value | Result |
   |---|---|---|
   | h d ra lppd **rcomp xcomp accel** vbias fbias to plyfil (as in the DYD) | `999.` (vbias) | "Unable to open playback file 999.", flat |
   | h d ra lppd **rcomp xcomp** vbias fbias to plyfil | `999.` (fbias) | same error |
   | h d ra lppd vbias fbias to plyfil | `vreg.txt` | **plays back**, POC V 1.0346 → 1.0482 |
   | all on one line / the `/****` line changed to `#` | — | still fails: the layout is not the cause |

4. **Check the manual** (`MOD_PSLF\05_DOCS\PSLF Dynamic Models\PSLF Dynamics Data.pdf`, gencls). It lists the slots.

## 3. Root cause

gencls reads its parameters **by position**, whatever keyword is written in front of each value:

```
H  D  Ra  Lppd  rcomp(vbias)  xcomp(fbias)  t0  file  tf0  tf1
```

- `rcomp` and `vbias` are the same slot, and so are `xcomp` and `fbias`. They are two names for one value
  (compensation as a generator, bias in playback).
- The playback file name is the **8th value** in the record.
- `accel` is not a gencls parameter at all (not in the manual or PSLF's gencls model file), but it still uses up a
  position.

The tool used to append `"vbias" 999. "fbias" 999. "to" 0.0 "plyfil" vreg.txt` to the existing record. With three
extra values in front, the file name landed in position 11 and position 8 held `999.`.

## 4. Fix procedure

- **By hand:** delete the extra lines (`rcomp`, `xcomp`, `accel`) from the slack gencls. All were 0 (the default), so
  nothing else changes.
- **What the PSLF Test Runner now does** (`04_GUI_V3\engine\playback.py`, `write_playback_dyd`, since 2026-10-29;
  same idea as PSS®E's PLBVF1 record):
  - comments out every line of the slack's gencls (and any other gencls that already plays a file) in the run's
    own `*_playback.dyd`;
  - writes a new gencls with only `mva h d ra lppd` from the original, then the playback line;
  - names anything dropped in the run log ("not carried over: rcomp, xcomp, accel");
  - **stops the run** if `term.log` says "Unable to open playback file", and if the played signal moves but the slack
    voltage (or POC frequency for Freg) moves less than 10 % of it.
- Refinement: `term.log` is written live, so it can be checked right after the DYD loads, before any simulating.

## 5. Worked example (verified, scratch workspace, tool engine run headless)

| Run | Before the fix | After |
|---|---|---|
| Shallow Basket Vreg Up, Excel | flat | grid V 1.0355 → 1.0498, POC Q −7.85 → −15.28 MVAr at 40 s |
| Shallow Basket Vreg Up, Step to 1.06 | flat | grid V 1.0355 → 1.0607, POC Q −7.85 → −26.42 MVAr |
| `SHALLOW_GFM_GEN_FLAT_Vreg_UP.dyd`, Excel | worked | unchanged, POC Q −7.89 → −21.85 |
| Shallow Basket Freg, 60 → 59.664 Hz | — | f 60.000 → 59.664, POC P 120.1 → 132.4 MW |
| Crimson Vreg Up, Step 230 → 235 kV | worked | unchanged, POC Q 0.38 → −40.27 MVAr |

## 6. Checklist

- [ ] Flat response in a playback run? Open `term.log` and search for "playback".
- [ ] Count the values in the slack gencls up to the file name: it must be the 8th.
- [ ] Look for `rcomp`, `xcomp`, `accel` or an old `plyfil` in the record.
- [ ] Don't trust "OK" on a playback run whose grid signal didn't move.

## 7. Open questions

- None yet.
