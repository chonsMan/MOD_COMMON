---
type: concept
sources:
  - MOD_COMMON/mod_runner
  - MOD_PSSE/CLAUDE.md
  - MOD_COMMON/PARITY.md
updated: 2026-11-06
tags: [concept, shared]
---
# mod_runner (shared with the PSLF app)

`MOD_COMMON\mod_runner` is imported by both the PSS®E app (MOD_PSSE) and the PSLF app (MOD_PSLF). Changing it
changes both. Modules:

| Module | What |
|---|---|
| [[mod_runner.plotting.plots]] | matplotlib figures per test (GUI + run folder) |
| [[mod_runner.play_in]] | load / validate play-in CSVs, initial conditions ([[play-in-initialization]]) |
| [[mod_runner.playback]] | Vreg / Freg profiles from Excel or a single step |
| [[mod_runner.network]] | tie-lines between POC and slack (Vreg Step) |
| [[mod_runner.calculator]], [[mod_runner.gui.calculator]] | the [[calculator]] |
| [[mod_runner.gui.runs_panel]] | Runs list: show, rename, keep, delete |
| [[mod_runner.gui.plot_panel]] | embedded plot canvas |
| [[mod_runner.gui.proc_guard]] | workers tied to the GUI's lifetime (Job Object) |
| [[mod_runner.gui.profile_editor]] | PRC Profiles / MQT Profiles window |
| [[mod_runner.prc.report]] | PRC-029-1 Evidence Summary into the draft Word report |

What one app has and the other lacks: `MOD_COMMON\PARITY.md` (update its row whenever a feature is added to either
app). Parity checks need a line-by-line code diff, not feature lists (memory note, 2026-10).
