---
type: workflow
sources:
  - MOD_PSSE/CLAUDE.md (Commands)
  - MOD_PSSE/06_MARKDOWN/PSSE_Test_Runner_README.md
updated: 2026-11-06
tags: [workflow]
---
# Run the GUI

```
cd MOD_PSSE\04_GUI_V1
..\.venv\Scripts\python.exe run_gui.py
```

Python 3.14 in the project `.venv` (matches PSS®E 36.6 `PSSPY314`; `.venv312` is old and unused). Needs a PSS®E
license. First run: Settings ([[gui.settings_dialog]]) for the workspace and the PSSBIN folder
([[workspace-and-folders]]). Then pick a category and test, fill the form ([[registry-driven-tests]]), Run; the log
streams live ([[gui.log_panel]]), results plot when done; past runs in the Runs panel. Code changes need a GUI
restart. User guide: [[source-readme]].
