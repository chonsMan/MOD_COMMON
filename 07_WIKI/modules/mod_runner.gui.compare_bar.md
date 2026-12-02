---
type: module
module: mod_runner.gui.compare_bar
area: shared
source: MOD_COMMON\mod_runner\gui\compare_bar.py
source_sha: 3adfadc55f25
updated: 2026-12-02
tags: [module, shared]
---
# mod_runner.gui.compare_bar

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\gui\compare_bar.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/gui/compare_bar.py)  ·  119 lines  ·  v1 (shared)

> **Purpose:** The Plot's Compare bar: 📌 Pin (the run shown), 📂 Pin folder… (any run folder, e.g. one saved under
> 01_CLIENTS or the other app's), Compare tick, "Ref: `<name>`", ✕ (unpin).
>
> **Notes:** Plan: MOD_PSLF `06_MARKDOWN\completed\Plot_Compare_Plan.md`. The app keeps the pin in user_settings.json
> (on_save) and redraws the figure shown when anything changes (on_change); plotting/compare.py draws the
> reference.
> A suite step pins its whole suite (compare.pin_target). A pinned folder that is gone is dropped when used.

**Imports:** [[mod_runner.plotting.compare]], [[settings]]
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_name` | 21 |  |
| def | `_under` | 30 |  |
| class | `CompareBar` | 40 |  |
<!-- auto:end -->

## In context

The Plot's Compare bar (pin a run or a run folder as reference); the drawing is [[mod_runner.plotting.compare]]. Plan: MOD_PSLF `06_MARKDOWN\completed\Plot_Compare_Plan.md` (module header). Shared, see [[mod_runner-package]].
