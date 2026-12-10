---
type: module
module: mod_runner.gui.profile_editor
area: shared
source: MOD_COMMON\mod_runner\gui\profile_editor.py
source_sha: bd7d5e2e4d34
updated: 2026-11-11
tags: [module, shared]
---
# mod_runner.gui.profile_editor

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\gui\profile_editor.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/gui/profile_editor.py)  ·  287 lines  ·  v1 (shared)

> **Purpose:** The PRC Profiles window (toolbar button): edit the PRC-029-1 profiles (HVRT, LVRT PV / BESS, LVRT Wind,
> HFRT, LFRT) as time / voltage / frequency tables, with a preview of the played signal. The PSS(R)E app's MQT
> Profiles window is the same editor with its own title, columns per profile and a region choice.
>
> **Notes:** Each app passes its own profiles, built-in rows, check and preview (`engine\prc\suite.py`: the PSLF app's
> rows are a step table, the PSS(R)E app's are PLB breakpoints), so the format stays the app's.
> Only profiles that differ from the built-in one are saved (user_settings.json "prc_profiles"); the app puts
> them in a PRC-029-1 run's config, so a run (and each step's config.json) carries the profile it played.
> Double-click a cell to edit it (Enter keeps, Esc cancels). Nothing touches the simulator.
> Optional (defaults = the PRC window): title; columns {key: ((column, heading), ...)}; groups {key: group}
> (a first choice, e.g. the region, that narrows the profile list); check / preview as {key: function};
> texts {"same", "differs", "reset": the state / reset button wording, "save_is_builtin": True when Save
> writes the source itself, so what's saved becomes what the rows are compared with}. on_save may raise
> ValueError: the message is shown and nothing counts as saved.
> on_overwrite(key, rows) (the PSS(R)E MQT window, engineer 2026-11-11): adds the Overwrite Excel button,
> which, after a confirmation, writes the shown profile's rows into its source (the region workbook) for
> good; they become its built-in rows, and on_save gets the saved edits without it. Save alone never
> touches the source. It may raise ValueError (e.g. the workbook is open in Excel).

**Imports:** [[gui.theme]]
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `ProfileEditor` | 39 |  |
<!-- auto:end -->

## In context

PRC Profiles / MQT Profiles window ([[prc-029-1]], [[mqt-profile-workbooks]]).
