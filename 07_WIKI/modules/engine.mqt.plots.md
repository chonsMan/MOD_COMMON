---
type: module
module: engine.mqt.plots
area: app
source: MOD_PSSE\04_GUI_V1\engine\mqt\plots.py
source_sha: 68c34e92224d
updated: 2026-12-04
tags: [module, app]
---
# engine.mqt.plots

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\mqt\plots.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/mqt/plots.py)  ·  248 lines  ·  v1

> **Purpose:** MQT test step figure: POC V/Q/P/f for every test (since 2026-12-03; frequency playback was f first, Pref
> P first), the Pref profile on the P panel, the fault shaded, the SCR test's SCR dashed orange on a right-hand
> axis of every panel (2026-12-03; was a marked line per change), and the trip marker; the
> POI / Slack / Units traces when added, and the test's PSCAD / TSAT results drawn over it.
>
> **Notes:** Plan: `06_MARKDOWN\completed\MQT_Tests_Plan.md` section 5.2, MQT_V2_Plan.md section 6.3. Drawn as the PRC step
> figure (engine/prc/plots.py, whose panels and trip rules it uses). The played profile isn't drawn (it is at
> the slack, not the POC). With nothing added and no overlay the figure is as it was before them.
> Colour = location, line style = source: the main trace keeps its panel colour, POI / Slack / Units one colour
> each (LOC_COLORS); PSS(R)E solid, PSCAD black dashed, TSAT brown dotted (STYLES, SOURCE_COLORS; engineer
> 2026-12-03). Start (the MQT form's, run value plot_start): every trace from that time, the axes fitted to
> what is shown; a file's offset still shifts it (the per-file start is gone). The legend names each location once
> and has one line per source. Axes are fitted to every trace shown, the overlays' too (engineer, 2026-12-03:
> a file far off was clipped out of view).
> Like with like: the main trace's V overlay is the file's POC signal when the bus shown is the POC, its POI
> signal when it is the POI bus, none for another bus (the legend says so); P / Q are always the POC's. f is
> one value for the plant (engineer, 2026-11-12): the file's frequency is drawn whatever the bus.
> POI (engineer, 2026-11-11): the step's meta "poi" (bus, to, ck; MQT form), else the slack bus (the form's
> default): V / f from its `BUS<n>` channels, P / Q from results.csv poi_p / poi_q (out of the plant).
> The report figure (plot.png, report_figure) is the main trace on Auto with the test's files of the sources
> ticked on the MQT form (none ticked: no overlay).

**Imports:** [[engine.legend]], [[engine.plot_bus]], [[engine.prc.plots]], [[mod_runner.overlays]], [[mod_runner.plotting.plots]], [[settings]]
**Imported by:** [[engine.run_test]], [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `poi_bus` | 48 | The step's POI bus: the one it recorded, else the slack's (the MQT form's default). |
| def | `unavailable` | 54 | {location: why it can't be drawn for this step, or ""} for the Add ticks. |
| def | `_added` | 65 | [(time, values)] of the PSS(R)E traces of an added location on panel q. |
| def | `load_overlays` | 77 | The test's assigned PSCAD / TSAT files (overlays.json, default settings.MQT_OVERLAYS_FILE), read: |
| def | `_overlay_trace` | 105 | The file's trace shifted by the offset, cut to the axis (which starts at the plot's start time) and thinned |
| def | `_scr_axis` | 115 | The SCR test's SCR, dashed on a right-hand axis of the panel. The panel stays on top of it (its background |
| def | `_from` | 130 | d from the plot's start time on (the axes fit what is left). |
| def | `step_figure` | 139 | The step's four-panel figure; df = results.csv, its V / f drawn at bus (None = the POC, engine/plot_bus.py). |
| def | `report_figure` | 240 | plot.png: the main trace on Auto with the test's files of the sources ticked (sources, else the run's |
<!-- auto:end -->

## In context

MQT step figure; panels and trip rules from [[engine.prc.plots]] ([[trip-detection]]).
