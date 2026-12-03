---
type: module
module: mod_runner.gui.popout
area: shared
source: MOD_COMMON\mod_runner\gui\popout.py
source_sha: 0bc126693e03
updated: 2026-12-04
tags: [module, shared]
---
# mod_runner.gui.popout

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\gui\popout.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/gui/popout.py)  ·  68 lines  ·  v1 (shared; from MOD_PSSE 04_GUI_V1 gui/popout.py)

> **Purpose:** Pop a panel out of the main window into a window of its own, and dock it back (engineer, 2026-12-03: the
> Plots panel in both apps, the PSS(R)E MQT Tests list).
>
> **Notes:** The panel is a tk.Frame host (Tk's "wm manage" takes tk frames, not ttk ones) holding the real panel, so the
> panel and everything on it (its own Pop out button too) keep working as they are. detach() takes the host out
> of its place in the main window, restore() puts it back; closing the window docks it. No simulator, no app
> theme (the host's background is passed in).

**Imports:** nothing in the wiki
**Imported by:** [[gui.app]], [[gui.test_form]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `PopOut` | 18 |  |
| def | `host` | 66 | The tk.Frame a pop-out panel lives in (bg: the app's background). |
<!-- auto:end -->

## In context

**⧉ Pop out / ⧉ Dock** for a panel (engineer, 2026-12-03): both apps' Plots panel ([[gui.app]]) and the PSS®E MQT
Tests list ([[gui.test_form]], [[gui.mqt_checklist]]). The panel sits in a plain `tk.Frame` host because Tk's
`wm manage` takes tk frames, not ttk ones; the app passes `detach` / `restore` (paned-window forget / insert, or
grid forget / grid) and closing the window docks it. Shared, so no app theme: the host's background is passed in.
See [[mqt]].
