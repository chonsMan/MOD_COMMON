---
type: module
module: mod_runner.gui.proc_guard
area: shared
source: MOD_COMMON\mod_runner\gui\proc_guard.py
source_sha: 60308b11fa37
updated: 2026-11-06
tags: [module, shared]
---
# mod_runner.gui.proc_guard

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\gui\proc_guard.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/gui/proc_guard.py)  ·  143 lines  ·  shared; copied unchanged from IBR_Test_Tool\proc_guard.py (via MOD_PSSE 04_GUI_V1)

> **Purpose:** Tie run_suite worker subprocesses to the GUI's lifetime.
>
> **Notes:** A worker that outlives the GUI keeps PSS®E's handles on the staged DYR/PLB
> files in `MODELs\_temp` open, so every later run fails with PermissionError
> when it tries to rewrite them.  Popen children are independent on Windows,
> so this module (a) puts each worker in a Job Object marked
> KILL_ON_JOB_CLOSE, which makes the OS kill them if the GUI dies for any
> reason -- including Task Manager or a crash -- and (b) exposes
> terminate_all() so a wedged run can be aborted in place.
> Both Test Runners use it (each gui/app.py registers its workers).
> PSLF app: PSLF is the worker's child, so it is in the job too; runs that leave PSLF open for you
> (Inspect Case, State Estimation with Leave PSLF open) are not registered (gui/app.py).

**Imports:** nothing in the wiki
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `_IO_COUNTERS` | 33 |  |
| class | `_JOBOBJECT_BASIC_LIMIT_INFORMATION` | 42 |  |
| class | `_JOBOBJECT_EXTENDED_LIMIT_INFORMATION` | 54 |  |
| def | `_get_job` | 63 | Create (once) a job object whose closure kills every process assigned to it. |
| def | `register` | 93 | Track a worker subprocess and bind its lifetime to this process. |
| def | `any_alive` | 119 | True if a worker from this session is still running. |
| def | `terminate_all` | 124 | Kill any worker still running, so it releases its DYR/PLB handles. |
<!-- auto:end -->

## In context

Ties workers to the GUI's lifetime ([[two-process-architecture]]).
