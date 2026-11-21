---
type: concept
sources:
  - MOD_PSSE/CLAUDE.md (Folder rules)
  - MOD_PSSE/04_GUI_V1/settings.py
updated: 2026-11-06
tags: [concept, folders, rules]
---
# Workspace and folders

Paths live **only** in [[settings]] (`set_workspace`); nothing else hard-codes one. Per-user config (workspace,
PSSBIN, Save folder) in `04_GUI_V1\app_config.json` (packaged: `%APPDATA%\PSSE Test Runner`); remembered form inputs
in `user_settings.json`. Changed in the GUI's Settings dialog ([[gui.settings_dialog]]).

**Workspace** (default `MOD_PSSE\02_WRK_DIR`):

| Folder | What | Rule |
|---|---|---|
| `01_MODELS` | SAV / DYR inputs | never written by the engine (only exception: Diagram's `<sld>.png`) |
| `02_PLAY_IN` | `MOD\FIELD` play-in CSVs; `MOD\PSCAD`, `MQT\PSCAD`, `MQT\TSAT` results (since 2026-11-05) | |
| `03_REPORTS` | draft PRC-029-1 reports; Report… writes `<draft> - filled.docx` | |
| `_runs` | output ([[run-folder]]); `_se_cache`, `_mqt_cases`, `_inspect`, `_se_stage`, `_diagram` | delete test runs you create |

Older workspaces (`02_MODELS` / `03_PLAY_IN`, every `01_CLIENTS` folder) still work (`settings.LEGACY_FOLDERS`).

**Repo folders** (`MOD_PSSE`): `00_DO_NOT_ALTER` original scripts, **never edit**; `01_CLIENTS` client
deliverables, **don't modify**; `03_COMMON_SCRIPTS` standalone scripts ([[scripts.Plant_Tools]],
[[scripts.stateEstimation_v36]]): `04_GUI_V1` imports nothing from them; `V2_SCRIPTS` standalone MQT / PRC scripts
([[standalone-v2-scripts]]), also not imported by the app; `04_GUI_V1` the app; `05_DOCS` reference
(model library PDFs for VAR / ICON indices, standards); `06_MARKDOWN` docs (finished plans in `completed\`);
`07_REPORT_TABLES` not built; `08_BUILD` [[packaging]].

`MQT_PROFILES` in the repo root since 2026-11-11 ([[mqt-profile-workbooks]], engineer's only; before that in
`MOD_COMMON`). Outside: `MOD_COMMON\mod_runner`
([[mod_runner-package]]), the IBR Test Tool (read only from here). A Claude Code hook blocks writes to the
protected folders.

Planned (engineer, 2026-11-06, MQT v2 plan §13): `02_WRK_DIR` holds one plant at a time and moves whole to
`01_CLIENTS` when the work is done. State-estimated cases go to `01_MODELS\_se_cases\` (like `01_MODELS\_playback`);
the client's SAV stays in `01_MODELS` ([[state-estimation-test]]).
