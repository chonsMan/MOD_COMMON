---
type: module
module: mod_runner.gui.report_panel
area: shared
source: MOD_COMMON\mod_runner\gui\report_panel.py
source_sha: d90b3e32ead0
updated: 2026-12-04
tags: [module, shared]
---
# mod_runner.gui.report_panel

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\gui\report_panel.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/gui/report_panel.py)  ·  122 lines

> **Purpose:** "MOD" tab (was "Report"), shared by the PSLF and PSS(R)E apps: run the app's 07_REPORT_TABLES tools on an existing Word
> report
> Check parameter tables      report_tables.py check   REPORT MODELFILE
> Update parameter tables…    report_tables.py update  REPORT MODELFILE -o NEW   (never overwrites the report)
> Check steady-state tables   steady_state_check.py    REPORT SAV [--dyd DYD | --dyr DYR]   (starts the
> simulator)
> Add plots…                  report_plots.py          REPORT RUNS -o "REPORT - plots.docx"
>
> **Notes:** The tools run in the worker process (run_worker.run_tool), so the simulator never loads in the GUI and the
> output streams into the log like a test run. Each app passes its simulator name and model file kind (PSLF
> DYD, PSS(R)E DYR); paths come from the app's own settings module.

**Imports:** [[settings]]
**Imported by:** [[gui.app]], [[gui.mqt_panel]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `ReportPanel` | 21 |  |
<!-- auto:end -->

## In context

The Report tab itself ([[report-tab]]), shared since 2026-12-02 (was PSLF `gui/report_panel.py`). Each app passes its simulator name and model file kind; buttons start a worker tool run ([[run_worker]] `run_tool`, [[gui.app]] `_launch_tool`). PSS®E shows it only in builds with MOD ([[packaging]]).
