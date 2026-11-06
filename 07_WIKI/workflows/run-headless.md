---
type: workflow
sources:
  - MOD_PSSE/CLAUDE.md (Commands)
  - MOD_PSSE/04_GUI_V1/run_worker.py
updated: 2026-11-06
tags: [workflow]
---
# Run a test headless

```
cd MOD_PSSE\04_GUI_V1
..\.venv\Scripts\python.exe run_worker.py <config.json> [<run folder>]
```

`config.json` = `{"test": "<key>", "values": {...}}` (keys and values: [[engine.registry]]). **Any run folder's
`config.json` can be re-run**: this is the way to test engine changes ([[run_worker]]). Suites (PRC, MQT) work the
same; each step's own `config.json` re-runs that step alone. The worker reads its workspace from `app_config.json`
at startup. For MQT use [[check-mqt]]. Put scratch runs outside the workspace, or delete them after.
