---
type: concept
sources:
  - MOD_PSSE/04_GUI_V1/engine/mqt/plan.py
  - MOD_PSSE/04_GUI_V1/engine/mqt/suite.py
  - MOD_PSSE/04_GUI_V1/gui/app.py (_mqt_profile_args)
  - MOD_PSSE/06_MARKDOWN/MQT_V2_Plan.md §13 (last entry)
  - MOD_PSSE/CLAUDE.md (Folder rules)
updated: 2026-11-11
tags: [concept, mqt, profiles]
---
# MQT profile workbooks

The profiles **are** the region workbooks (engineer, 2026-11-05): `MOD_PSSE\MQT_PROFILES\<REGION>\*.xlsx`
(`settings.MQT_PROFILE_DIR`; moved from `MOD_COMMON` on 2026-11-11; `make_dist` copies the folder into the zip).

- Read as they are every time used ([[engine.mqt.plan]] `read_profile`, cached until the file changes): first
  sheet, header row and rows, "Note" columns left out.
- How a kind plays the rows ([[engine.mqt.suite]] `played`): flat -> t_stop; fault -> t_fault, t_clear, t_stop,
  Rf / Xf (0 / 0 = bolted; Xf < -1e10 = PSS®E's bolted); playback -> time / voltage / frequency PLB breakpoints
  ([[plbvf1-playback]]); pref -> time, MW; scr -> time, SCR ([[scr-and-zsorce]]).
- A workbook no plan test names becomes a test (kind from its columns / name); a test whose workbook is gone drops
  out. So adding, renaming or removing a workbook changes the region's tests.
- A workbook that won't play (times out of order) is flagged in the checklist and skipped in a run, never fixed by
  the app.

## Two ways to change a profile (engineer, 2026-11-11)

- **Excel** is the executive command: permanent, for everyone who uses the folder.
- **MQT Profiles window** ([[mod_runner.gui.profile_editor]], one entry per workbook): **Save** keeps the edited rows
  for this user only, `user_settings.json` `mqt_profiles` = `{"<REGION>/<file>": {columns, rows, base}}`; the
  workbook isn't touched. [[engine.mqt.plan]] `set_edits` lays them over the workbooks in `builtin` (the test has
  `edited`, the checklist marks it, the log says "(edited)"); a run carries them as `profile_edits`, so its
  `config.json` re-runs the same. **Overwrite Excel…** asks first, then writes the shown profile into its workbook
  (`write_profile`) and drops that edit.
- An edit whose workbook changed since it was made (`base` isn't the workbook's rows any more) is left out
  (`edit_of`): the Excel wins.
- Before 2026-11-11 Save wrote the workbook and nothing was kept per user.
- **Rule:** the engineer's to change. Never write them from a test or script; test saves and overwrites go to a copy
  (point `settings.MQT_PROFILE_DIR` at it).

Known workbook issues (the engineer's to fix): SRP `11_2`, SRP `18_2`, MISO `5.1.4b` first step at 59.7 Hz where
BPM-015 says 59.97 Hz ([[miso-bpm-015]]).
