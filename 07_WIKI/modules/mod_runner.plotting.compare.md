---
type: module
module: mod_runner.plotting.compare
area: shared
source: MOD_COMMON\mod_runner\plotting\compare.py
source_sha: 519e5b900359
updated: 2026-12-02
tags: [module, shared]
---
# mod_runner.plotting.compare

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\plotting\compare.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/plotting/compare.py)  ·  123 lines  ·  v1 (shared)

> **Purpose:** Compare (Pin as reference): draw a pinned reference run over a figure already built.
>
> **Notes:** Plan: MOD_PSLF `06_MARKDOWN\completed\Plot_Compare_Plan.md` (idea: the IBR Test Tool's Pin as Reference).
> The figure builders tag each model line with gid = its results.csv column ("poc_q", "g1001_1_q") or
> "`raw:<column>`" for a raw channel; measured play-in, PSCAD / TSAT and markers carry no gid and get no twin.
> The twin is the reference's same column: the line's colour and width, dotted, alpha 0.8, "`<label>` (ref)".
> Each run keeps its own time vector (no shift). x limits are kept; y limits widen to fit the reference.
> Screen only: never used for plot.png or report figures. No tk, no simulator.

**Imports:** nothing in the wiki
**Imported by:** [[gui.app]], [[mod_runner.gui.compare_bar]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `pin_target` | 22 | The folder to pin for the run shown: a suite step pins its whole suite (the folder above it holds a config.json), |
| def | `is_run_folder` | 29 | A folder that can be pinned: it has a results.csv, or a step subfolder that has one. |
| def | `reference_dir` | 39 | (folder whose results.csv is the reference for shown_dir, "") or (None, why not). |
| def | `_a` | 51 |  |
| def | `add_reference` | 55 | Draw ref_df's column (raw_df(): the raw channel table, called only when a raw line is shown) under every tagged |
| def | `_widen_y` | 91 | Widen the y axis (never narrow it) so the reference traces inside the time window fit. |
| def | `_extend_legend` | 109 | The legend as it was plus a "(ref)" entry after each line it lists (custom handles kept). |
<!-- auto:end -->

## In context

Draws a pinned reference run over the figure shown (Compare); model lines are matched by their `gid` = results.csv column, so every plot must tag its lines (module header). Screen only. Bar: [[mod_runner.gui.compare_bar]]; plots: [[mod_runner.plotting.plots]].
