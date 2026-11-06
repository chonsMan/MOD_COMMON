---
type: concept
sources:
  - MOD_PSSE/04_GUI_V1/engine/mqt/plan.py
  - MOD_PSSE/04_GUI_V1/engine/mqt/suite.py
  - MOD_PSSE/CLAUDE.md (Folder rules)
updated: 2026-11-06
tags: [concept, mqt, profiles]
---
# MQT profile workbooks

The profiles **are** the region workbooks (engineer, 2026-11-05): `MOD_COMMON\MQT_PROFILES\<REGION>\*.xlsx`
(`settings.MQT_PROFILE_DIR`; packaged: `<root>\MQT_PROFILES`, copied by `make_dist`).

- Read as they are every time used ([[engine.mqt.plan]] `read_profile`, cached until the file changes): first
  sheet, header row and rows, "Note" columns left out.
- How a kind plays the rows ([[engine.mqt.suite]] `played`): flat -> t_stop; fault -> t_fault, t_clear, t_stop,
  Rf / Xf (0 / 0 = bolted; Xf < -1e10 = PSS®E's bolted); playback -> time / voltage / frequency PLB breakpoints
  ([[plbvf1-playback]]); pref -> time, MW; scr -> time, SCR ([[scr-and-zsorce]]).
- A workbook no plan test names becomes a test (kind from its columns / name); a test whose workbook is gone drops
  out. So adding, renaming or removing a workbook changes the region's tests.
- A workbook that won't play (times out of order) is flagged in the checklist and skipped in a run, never fixed by
  the app.
- The MQT Profiles window ([[mod_runner.gui.profile_editor]]) shows one entry per workbook; **Save writes the
  workbook**; nothing goes to `user_settings.json`.
- **Rule:** the engineer's to change. Never write them from a test or script (a hook blocks Claude from it); test
  saves go to a copy.

Known workbook issues (the engineer's to fix): SRP `11_2`, SRP `18_2`, MISO `5.1.4b` first step at 59.7 Hz where
BPM-015 says 59.97 Hz ([[miso-bpm-015]]).
