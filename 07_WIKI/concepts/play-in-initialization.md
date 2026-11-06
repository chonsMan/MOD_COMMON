---
type: concept
sources:
  - MOD_PSSE/04_GUI_V1/engine/initial_conditions.py
  - MOD_COMMON/mod_runner/play_in.py
  - MOD_PSSE/CLAUDE.md
updated: 2026-11-06
tags: [concept, mod, state-estimation]
---
# Play-in initialization

MOD tests compare the model with **measured play-in data** (CSV: Time, Voltage, Reactive Power, Real Power;
`MOD\FIELD` in the play-in folder). "Initialize from play-in" (on by default) makes the case start where the
measurement starts:

1. [[mod_runner.play_in]] loads and validates the CSV and takes V0 / P0 / Q0 from its first seconds (window,
   minimum samples, method: form fields `ic_window`, `ic_min_samples`, `ic_method`; previewed live on the form,
   [[gui.test_form]]).
2. [[engine.initial_conditions]] `initialize_case` state-estimates the base SAV on the [[pom-branch]] to those
   targets in WMOD 3 ([[state-estimation]], [[wmod-control-modes]]) into `<run>\initialized.sav`; `01_MODELS` is
   never touched.
3. After `strt_2` the t = 0 POC values are checked against the targets (`run_test._ic_check`, in `meta.json`).

**Cache:** solved cases are kept in `_runs\_se_cache`, keyed on base SAV (path, size, mtime) + targets + branch +
tolerances, so re-running the same play-in (e.g. after a DYR tweak) skips the SE. Same idea as
[[mqt-kept-cases]], which replaced the old `_se_cache\mqt_*` files for MQT.

Replaces the manual workflow: average the play-in, run the SE script, pick the new SAV.
