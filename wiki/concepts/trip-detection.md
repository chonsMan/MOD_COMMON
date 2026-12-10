---
type: concept
sources:
  - MOD_PSSE/04_GUI_V1/engine/prc/plots.py (header)
updated: 2026-11-06
tags: [concept, prc, mqt]
---
# Trip detection

How PRC and MQT steps report a trip ([[engine.prc.plots]] `find_trip`, used by [[engine.mqt.plots]] too):

1. **Relay trip:** the first one PSS®E reports, `Breaker timer timed out at TIME = ... for ...`, read from
   `log.txt` or `psse_report.txt` (quiet mode). Its "TRIPPED AT TIME" line prints `*******` past 100 s, so the
   breaker-timer line is used.
2. **Possible trip** (no relay message): a unit's P falls below max(2 % of its P at t = 0, 0.5 MW) and stays there
   to the end of the run. A dip that recovers (momentary cessation) is not one.

Shown as a marker on the step figure and a note in the PRC / MQT tab ([[gui.step_panel]] `trip_note`). Whether a
trip is a failure is the engineer's call (MQT protection tests are *expected* to trip). Before diagnosing a run,
read the Training guide ([[source-training-guide]]).
