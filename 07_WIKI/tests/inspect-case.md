---
type: test
sources:
  - MOD_PSSE/04_GUI_V1/gui/app.py
  - MOD_PSSE/06_MARKDOWN/PSSE_Test_Runner_README.md (Inspect Case)
updated: 2026-11-06
tags: [test, tool]
---
# Inspect Case

Runs headless (TestDef `inspect`, [[engine.run_test]] `_write_inspect_files`) into `_runs\_inspect` (overwritten
each time): the solved case, the DYR and `open_case.py`. "Open in PSS®E" then starts PSS®E in that folder, and
`open_case.py` loads the original SAV (e.g. in `01_MODELS`). Shows the plant controller and units it finds
([[ppc-families]]). GUI: [[gui.app]].
