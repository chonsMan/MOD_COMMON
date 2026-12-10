# L02: MPT tap auto-adjust — when PSS®E moves the tap in a load flow

Taught 2026-10-20 on Scatter Wash (`02_WRK_DIR\01_MODELS\ScatterWash_fullTap.sav`, 3-winding MPT
999001 / 999002 / 999005, winding 1 regulating).

## 1. Symptom

- The engineer set the MPT tap to 1.10, solved, and the tap stayed at 1.10. Auto adjust was on and the winding was in
  voltage control mode, so the question was: why didn't PSS®E move it back?

## 2. Diagnosis (the reusable part)

1. **Read the regulating winding's data**, not just the ratio (`wndint` / `wnddat`, or the SAV's transformer
   spreadsheet). Here, winding 1 (verified):

   | Item | Value |
   |---|---|
   | RATIO | **1.10** (= RMAX; RMIN 0.90, 33 positions, STEP 0.00625) |
   | Control mode (CNTRL2 / COD) | 1 = voltage; auto adjust (CNTRL) on |
   | Controlled bus (ICONT) | **999002** (the MV side) |
   | VMIN – VMAX | **0.90 – 1.10** |

2. **Solve and read the controlled bus voltage**: 999002 = **0.9619 p.u.**
3. **Compare it with VMIN – VMAX.** 0.9619 is inside 0.90 – 1.10 (and would be inside 0.95 – 1.05 too). Nothing to
   correct, so the tap stays.
4. **Note what "tap 1.10" means**: a ratio of 1.10, not a bus at 1.10 p.u. A higher ratio pulls the MV side *down*
   (here to 0.962).

## 3. Root cause

PSS®E only adjusts a tap when the controlled bus is **outside** its band. The band in this case (0.90 – 1.10) is wide
enough that the tapped voltage was acceptable.

### When auto-adjust kicks in (all must hold)

1. **The solve's tap option is on**: FNSL option 1 = 1 (stepping) or 2 (direct), not 0 / "lock taps". When the solve
   does not set it, the case's saved solution-option setting is used.
2. **The winding is in voltage control with auto adjust on** (COD = ±1 with control enabled; a negative COD means off).
3. **The controlled bus (ICONT) is outside VMIN – VMAX.**
4. **The flow is nearly solved first**: taps are only adjusted once the mismatch is below the adjustment threshold
   (ADJTHR); then PSS®E moves the tap and solves again.
5. **The tap is not at its limit in the needed direction.** Here the ratio is at RMAX: if 999002 were *above* the
   band, the tap would need to go higher and could not.

It stops as soon as the bus is **just inside** the band. It does not aim for the middle.

## 4. Fix procedure

- To have PSS®E pull the MV bus toward 1.0 itself: **narrow the band** (e.g. 0.99 – 1.01) and solve with taps
  unlocked (stepping or direct).
- To hold a tap you chose by hand: lock taps in the solve (or keep the band wide enough that the voltage is inside it).
- Remember the two places where the band does **not** decide the tap in this tool:
  - **State estimation** locks taps in its own solve (FDNS option 1 = 0) and moves the MPT tap itself to hold the MV
    bus at 0.99 – 1.01.
  - **Dynamic runs**: the run's opening load flow locks taps too (FNSL option 1 = 0), and there is no tap-changer
    model, so the tap stays where the SE left it.
- So within the tool, widening VMIN / VMAX is **not** needed to hold a tap. It only matters if the case is solved
  elsewhere with tap adjustment on (e.g. by hand in PSS®E). Widening the band is the safer way to protect it there:
  turning auto adjust off would trip the tool's pre-run tap warning.

## 5. Worked example (verified, in memory, nothing saved)

Only the band on winding 1 changed; same case, same starting ratio 1.10:

| Band | Taps locked | Stepping | Direct |
|---|---|---|---|
| 0.95 – 1.05 | 1.10 → 0.9619 | 1.10 → 0.9619 | 1.10 → 0.9619 |
| 0.99 – 1.01 | 1.10 → 0.9619 | **1.0625 → 0.9942** | **1.05 → 1.0054** |

- Stepping moved in 0.00625 steps and stopped at 0.9942, just inside 0.99.
- Direct jumped to 1.05 (1.0054), also just inside the band.
- Lower ratio → higher MV voltage.

Scripts: the session scratchpad `fulltap\probe.py` and `fulltap\demo.py` (temporary, not kept in the repo).

## 6. Checklist

- [ ] Which winding regulates, and which bus is ICONT?
- [ ] Is that bus's solved voltage outside VMIN – VMAX? If not, no tap will move.
- [ ] Is the solve's tap option stepping/direct, not locked?
- [ ] Is the control mode voltage with auto adjust on?
- [ ] Is the ratio already at RMAX / RMIN in the direction it would need to go?
- [ ] Is this a load flow at all? SE and dynamics don't use the band.

## 7. Open questions

- None yet.
