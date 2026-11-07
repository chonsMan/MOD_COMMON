---
type: module
module: engine.psse_session
area: app
source: MOD_PSSE\04_GUI_V1\engine\psse_session.py
source_sha: c1d654b234ff
updated: 2026-11-06
tags: [module, app]
---
# engine.psse_session

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\psse_session.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/psse_session.py)  ·  101 lines  ·  v1

> **Purpose:** Import psspy from the configured PSS(R)E install, start it, and route its output
>
> **Notes:** Only the worker process imports psspy. The GUI process must never call api().
> psspy runs inside the worker process (no separate PSS(R)E program), so Stop = kill the worker.
> The worker chdir's into the run folder: PLBVF1 finds its .plb by bare name in the working folder.

**Imports:** [[settings]]
**Imported by:** [[engine.initial_conditions]], [[engine.lag_tap_guard]], [[engine.mqt.cases]], [[engine.mqt.runner]], [[engine.mqt.suite]], [[engine.network]], [[engine.playback]], [[engine.prc.runner]], [[engine.prc.suite]], [[engine.run_test]], [[engine.se_cases]], [[engine.state_estimation]], [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `emit` | 20 | Print a machine-readable event line for the GUI (see settings.EVENT_PREFIX). |
| def | `log` | 26 |  |
| def | `check_install` | 30 | Return a list of problems with the PSS(R)E install (empty list = OK). |
| def | `api` | 41 | Import psse36 / psspy / dyntools from the configured install. Returns (psspy, dyntools). |
| class | `PsseSession` | 60 | Context manager: psseinit with output routed through Python, working folder = run folder. |
<!-- auto:end -->

## In context

Imports psspy from the configured install inside the worker ([[two-process-architecture]]).
