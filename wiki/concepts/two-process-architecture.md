---
type: concept
sources:
  - MOD_PSSE/CLAUDE.md (Architecture)
  - MOD_PSSE/04_GUI_V1/engine/psse_session.py
updated: 2026-11-06
tags: [concept, architecture]
---
# Two-process architecture

The GUI and PSS®E never share a process.

- **GUI process** ([[gui.app]], started by [[run_gui]]): Tkinter only; **never imports psspy**. One run at a time.
- **Worker process** ([[run_worker]] `<config.json> [<run folder>]`): spawned per run (`settings.WORKER_CMD`,
  [[settings]]); imports psspy from the configured PSS®E install and runs it **in-process**
  ([[engine.psse_session]]). Stop = kill the worker (`taskkill`).
- Workers are put in a Windows Job Object ([[mod_runner.gui.proc_guard]]) so they die with the GUI and don't keep
  DYR / PLB files locked.
- The worker prints log lines plus machine-readable events prefixed `@@` + JSON (`psse_session.emit`); the GUI
  parses them from stdout. `run_worker.py` tees everything into the run's `log.txt`.
- The worker **chdirs into the run folder**: [[plbvf1-playback]] finds its `.plb` by bare name there.
- Suites ([[prc-029-1]], [[mqt]]) start one worker **per step**: PSS®E keeps a loaded DYR open across `psseinit`,
  and DELT / channels carry over, so steps can't share a process ([[engine.prc.runner]] notes). The suite process
  itself never starts PSS®E (an MQT run reads its loaded SAV in a `00_case` worker step: [[mqt]]).
- PSS®E resets output routing on every `psseinit`, so quiet routing is re-applied in `PsseSession.restart`.

Why: psspy runs in-process, so its output and crashes would otherwise be the GUI's
([[source-psse-gui-plan]] §4.2).
