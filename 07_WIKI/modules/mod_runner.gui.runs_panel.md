---
type: module
module: mod_runner.gui.runs_panel
area: shared
source: MOD_COMMON\mod_runner\gui\runs_panel.py
source_sha: ca790d7211a6
updated: 2026-11-06
tags: [module, shared]
---
# mod_runner.gui.runs_panel

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\gui\runs_panel.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/gui/runs_panel.py)  ·  395 lines  ·  v1 (shared; from MOD_PSLF 04_GUI_V3 runs_panel.py v3)

> **Purpose:** List past runs in the runs folder: show plots, rename, keep, delete / clear (to the Recycle Bin)
>
> **Notes:** Rename renames the run folder itself (the table shows folder names); runs are listed newest first by
> their start time, so renamed runs stay in order.
> Keep (★) sets meta.json "keep"; Clear all skips kept runs, _inspect, _se_cache and the run in progress.
> Save ★ copies the kept runs into a new folder (picked under 01_CLIENTS), plus an _inputs folder holding
> every SAV / DYD or DYR / play-in CSV / DYD playback file they used, so the saved set can be re-run
> (PSS(R)E: generated .plb files and playback DYRs are already inside each run folder).

**Imports:** [[gui.theme]], [[settings]]
**Imported by:** [[gui.app]], [[gui.channel_panel]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `load_run` | 31 | Return (config, meta, results_df or None) for a run folder. |
| def | `_read_meta` | 47 |  |
| def | `_update_meta` | 55 |  |
| def | `_folder_size` | 62 |  |
| def | `clean_folder_name` | 77 | Return (folder_name, problem). Windows-illegal characters become '_'; problem is None if the name is usable. |
| def | `_started` | 91 | Sort key: the run's start time from meta.json, else the folder's creation time. |
| class | `_SHFILEOPSTRUCTW` | 102 |  |
| def | `send_to_recycle_bin` | 108 | Move folders to the Windows Recycle Bin (undoable). Raises OSError if Windows refuses. |
| def | `save_runs` | 121 | Copy run folders to `target\<run>` and the inputs they used to `target\_inputs` (each file once). |
| class | `RunsPanel` | 159 |  |
<!-- auto:end -->

## In context

Runs list ([[run-folder]]).
