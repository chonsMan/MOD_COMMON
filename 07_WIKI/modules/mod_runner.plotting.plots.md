---
type: module
module: mod_runner.plotting.plots
area: shared
source: MOD_COMMON\mod_runner\plotting\plots.py
source_sha: 537ecceb1dbc
updated: 2026-12-02
tags: [module, shared]
---
# mod_runner.plotting.plots

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\plotting\plots.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/plotting/plots.py)  ·  237 lines  ·  v1 (shared; from MOD_PSLF 04_GUI_V3 plots.py v3, from pslf_plots_v2.py)

> **Purpose:** Build matplotlib Figures for each test (embedded in the GUI and saved to run folders)
>
> **Notes:** Uses matplotlib.figure.Figure directly (no pyplot, no plt.show), so it works inside Tkinter and in the
> headless worker. Model data is the results DataFrame: time, poc_v/p/q/f, `<unit>_v/p/q/f`.
> Shared by the PSLF and PSS(R)E Test Runners (MOD_COMMON); keep it simulator-free.

**Imports:** nothing in the wiki
**Imported by:** [[engine.mqt.plots]], [[engine.prc.plots]], [[engine.run_test]], [[gui.app]], [[gui.channel_panel]], [[mod_runner.prc.report]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_a` | 18 | numpy array (always pass arrays to ax.plot, never pandas Series). |
| def | `_style` | 23 | V2 sizes: report (sav_flag=1) is 16:9 with large fonts; screen is 12x6. |
| def | `_new_fig` | 30 | New figure. Plots carry no title (user preference); `title` is accepted but not drawn. |
| def | `_finish` | 37 |  |
| def | `_pad_ylim` | 48 | Centre the data with at least min_span of range, so a flat trace doesn't fill the axis with noise. |
| def | `plot_flat_run` | 58 |  |
| def | `_play_time` | 79 |  |
| def | `_play_voltage_pu` | 83 |  |
| def | `plot_mod026_vref` | 88 |  |
| def | `_single` | 112 |  |
| def | `plot_mod026_vreg` | 124 |  |
| def | `plot_mod027_fref` | 129 |  |
| def | `plot_mod027_freg` | 133 |  |
| def | `build_figure` | 148 |  |
| def | `plot_overlay` | 158 | runs = [(label, results_df), ...]. One subplot per channel, one line per run. |
| def | `plot_units` | 174 | V/P/Q/F: one line per online plant unit plus the POC (black dashed). Missing channels are skipped. |
| def | `plot_channels` | 206 | series = [(label, time, values, group[, gid]), ...]; each series carries its own time vector. gid: the line's id |
<!-- auto:end -->

## In context

Test figures for MOD / BENCH runs ([[mod-tests]], [[add-a-test]]).
