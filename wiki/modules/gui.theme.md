---
type: module
module: gui.theme
area: app
source: MOD_PSSE\04_GUI_V1\gui\theme.py
source_sha: 9c39ff927bbb
updated: 2026-12-04
tags: [module, app]
---
# gui.theme

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\theme.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/theme.py)  ·  174 lines  ·  v1 (copied from the PSLF GUI, 04_GUI_V3)

> **Purpose:** One place for the GUI look: palette, fonts, black borders, button and table styles
>
> **Notes:** Uses ttk's "clam" theme because it is the built-in theme that honours border colours on Windows.

**Imports:** nothing in the wiki
**Imported by:** [[gui.app]], [[gui.channel_panel]], [[gui.log_panel]], [[gui.mqt_checklist]], [[gui.overlay_window]], [[gui.step_panel]], [[gui.test_form]], [[mod_runner.gui.calculator]], [[mod_runner.gui.plot_panel]], [[mod_runner.gui.profile_editor]], [[mod_runner.gui.runs_panel]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `apply` | 41 |  |
| def | `stripe` | 107 | Alternate row shading and status colours for a Treeview (call after filling it). |
| def | `on_pick` | 116 | Call fn() when the user picks rows (click on a row, or Up / Down). Not on a refresh that re-selects rows, so a |
| def | `boxed` | 125 | A tk.Frame with a 1 px black border, for wrapping non-ttk widgets (plot canvas, log). |
| class | `Tip` | 130 | Hover text for a widget (a disabled one too): text, or a function giving it when shown ("" = none). |
| class | `Banner` | 155 | Navy header with the title, a gold accent stripe and a status pill on the right. |
<!-- auto:end -->

## In context

Colours, fonts and ttk styles.
