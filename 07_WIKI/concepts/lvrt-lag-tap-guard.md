---
type: concept
sources:
  - MOD_PSSE/04_GUI_V1/engine/lag_tap_guard.py
  - MOD_COMMON/06_MARKDOWN/Training/IBR Models/L01_LVRT_Trip_REEC_Vup_Latch.md
updated: 2026-11-06
tags: [concept, prc, models]
---
# LVRT lag tap guard

Problem (Training guide L01): after a deep LVRT dip in the **full lag** case, the REEC Iq lag takes Qext / Vt_filt
with Vt_filt still near the dip voltage, so Iq clamps at Imax and Ip = 0; while Vt > Vup (Voltage_dip = 1) it stays
frozen. The plant latches at P = 0 and can trip on its overvoltage relay.

Fix without touching the dynamic model ([[engine.lag_tap_guard]]): after the full-lag [[state-estimation]],
predict each inverter's post-fault terminal voltage with a load flow (every adjusted unit at P = 0 and
Q = Imax x V x MBASE, WMOD 1, taps locked). If it's over REEC Vup - `VUP_MARGIN` (0.005 p.u., engineer
2026-10-19), find the smallest MPT tap (real steps) that brings it under and re-run the SE with that tap as a limit
(`lag_tap_limit`), up to `MAX_ROUNDS` 3.

- Vdip / Vup / Imax come from the DYR (REEC CONs: [[ppc-families]]). The prediction matched every Scatter Wash lag
  run to 0.001 p.u. and errs high (safe side).
- Nothing it predicts is saved; the SE only sees `lag_tap_limit`.
- Used by the [[prc-029-1]] lag case (run from [[engine.run_test]]).
