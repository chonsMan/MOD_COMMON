---
type: module
module: run_worker
area: app
source: MOD_PSSE\04_GUI_V1\run_worker.py
source_sha: 9485e1378233
updated: 2026-12-02
tags: [module, app]
---
# run_worker

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\run_worker.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/run_worker.py)  ·  91 lines  ·  v1

> **Purpose:** Run ONE test headless from a JSON config. The GUI spawns one of these per run.
>
> **Usage:** python run_worker.py `<config.json>` [`<run` folder>]
> A run folder is given for a step of a PRC run (engine/prc/runner.py): the step runs into that folder and
> leaves the GUI's run_dir / done events to the suite.
> config.json = {"test": "mod026_vref", "values": {"sav": "...", "dyr": "...", ...}}
> (see engine/registry.py for test keys and value names; any run folder's config.json can be re-run)
> or {"tool": "report_tables" | "steady_state_check" | "report_plots", "args": [...]} (Report tab, no run
> folder; run_tool)

**Imports:** [[engine.run_test]]
**Imported by:** nothing in the wiki

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `Tee` | 27 | Write to the console (read live by the GUI) and to the run folder's log.txt. |
| def | `run_tool` | 43 | config = {"tool": "report_tables" / "steady_state_check" / "report_plots", "args": [...]}: the tool's own |
| def | `main` | 66 |  |
<!-- auto:end -->

## In context

Runs one config headless; the GUI's worker ([[run-headless]], [[two-process-architecture]]).
