# L06: POC P and Q missing — the plant controller monitors its own terminals

Taught 2026-10-29 (PSLF, PRC-029-1 suite). Applies to any test whose POC plots come from the plant controller's
monitored branch.

## 1. Symptom

- The PRC plots could not show POC P and Q for a plant whose repc_a monitored its own terminals.

## 2. Diagnosis (the reusable part)

1. **Read the plant controller record's bus fields.** repc_a / b / c take the regulated bus and the monitored branch
   (from, to, ck) from the record header. If the branch is left out, the controller measures the **unit's own**
   P and Q. If the regulated bus is left out, it regulates the unit's own bus.
2. **See where the app takes its POC channels from.** The PSLF app plots POC V / P / Q from the controller's
   monitored bus and branch (the PSS®E app was not checked for this case). In PSLF these are branch meters (imetr → `pbr` / `qbr` from → to, in MW / MVAr; vmetr `vbus`;
   fmetr `fbus`). With no monitored branch there is no POC branch to meter, so there are no POC P / Q channels.
   The PSLF app warns about this when it reads the case ("record has no monitored branch").
3. **Decide where the POC really is**: normally the MPT high side, metered toward the grid.

## 3. Root cause

The POC plots follow the controller's measurement point. That suits the usual case, but nothing forces the controller
to measure at the POC. A controller set up on its own terminals is a valid model (and may be what the DYD intends),
but it leaves the plots without a POC branch.

## 4. Fix procedure

- **PSLF Test Runner, PRC suite** (since 2026-10-29): fill **Plot from bus / Plot to bus / Plot circuit**
  (Advanced). Blank keeps the controller's branch.
  - POC P / Q then come from that branch (from → to), V and f from the from bus.
  - Missing meter records (`imetr`, `vmetr`, `fmetr`) are added to the step's own `prc.dyd` under
    "# Added for the PRC plots"; the DYD in `01_MODELS` is not changed.
  - Put the plant side (MPT HV) as the from bus so export plots positive.
- **Where a record sits in the DYD matters** (verified 2026-11-02 on `GWFPWR_1_UNITS_DYD.dyd`): PSLF reads every
  record below a "list of out of service models" line as out of service, with no warning. Meters appended at the end
  of such a DYD gave no channels; placed above that line, all eight appeared. The app now inserts them there.
- **A trailing `/` on the DYD's last record line swallows the next record** (verified 2026-12-06, SunStreams4): the
  repc_b ended `"Tw4" 0.02 /`, so an imetr appended after it (comments between) was read as more repc_b values.
  term.log showed 19 of 20 models read and the run had no POC P / Q. Removing that `/` fixed it. Count the
  "models read from file" line against the records you expect.
- **imetr meters one line or 2-winding transformer only** (verified, same case): across a 3-winding transformer's
  two end buses (34429 → 34431) PSLF stops with "Can't initialize [imetr] on line"; metering one winding (34429 →
  internal bus 365549) works.
- Don't move the controller's own measurement point just to get plots: that changes the model being tested.
- PSS®E app: no override yet (`MOD_COMMON\PARITY.md`).

## 5. Worked example (verified on Shallow Basket, not on the repc_a plant)

12 s HFRT step, scratch workspace:

| Plot branch | POC P | POC Q | Source |
|---|---|---|---|
| blank (controller's branch) | 139.08 MW | −5.06 MVAr | repc_d at 70001 |
| 70005 → 70001 (not metered in the DYD) | −139.06 MW | +3.79 MVAr | `imetr` added by the step |

The sign follows from → to (this pair was grid → plant), and Q differs by the line between the buses. A branch the
DYD already meters gets nothing added.

## 6. Checklist

- [ ] POC P / Q plots empty? Read the controller record: does it name a monitored branch?
- [ ] Choose the plot branch: from = plant side (MPT HV), to = grid side.
- [ ] Check the step log for the meters that were added.

## 7. Open questions

- Not yet rerun on the repc_a plant that showed the problem (estimate: the plot branch fills in POC P / Q).
