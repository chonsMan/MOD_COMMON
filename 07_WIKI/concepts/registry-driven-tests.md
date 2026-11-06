---
type: concept
sources:
  - MOD_PSSE/04_GUI_V1/engine/registry.py
  - MOD_PSSE/CLAUDE.md
updated: 2026-11-06
tags: [concept, architecture]
---
# Registry-driven tests

[[engine.registry]] holds every test as a `TestDef` (key, label, category, kind, playback, plot) with its `Field`s
(key, label, type, default, unit, help, optional, advanced, `show_if`). From that one table:

- the form is generated ([[gui.test_form]]; a `tests` field is the MQT checklist, [[gui.mqt_checklist]]);
- the worker knows what to run ([[engine.run_test]] `execute`);
- the plot is picked (`mod_runner/plotting/plots.py`, [[mod_runner.plotting.plots]]).

Categories: `MOD`, `PRC`, `MQT`, `BENCH` (`registry.CATEGORIES`). BENCH tests (keys `debug_*`, the category used
to be DEBUG) are copies of the MOD tests with the play-in fields stripped, derived automatically.

Internal TestDefs (not on the form): `prc_step`, `prc_base`, `mqt_step`, `mqt_case`, `inspect`, `se_stage`.

`show_if=("tests", (kinds...))` shows a field only while a ticked MQT test has one of those kinds (or `"op"`
when one runs on an operating point): how Plant Pmax / Pmin, SCR MFO / X/R and **Rebuild cases** appear.

How to add a test: [[add-a-test]]. Current test keys: [[mod-tests]], [[bench-tests]], [[prc-029-1]], [[mqt]],
[[state-estimation-test]].
