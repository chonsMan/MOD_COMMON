---
type: module
module: engine.prc.plots
area: app
source: MOD_PSSE\04_GUI_V1\engine\prc\plots.py
source_sha: 8f4ec39da127
updated: 2026-12-04
tags: [module, app]
---
# engine.prc.plots

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\prc\plots.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/prc/plots.py)  ·  150 lines  ·  v1

> **Purpose:** PRC-029-1 test step figures: POC V/Q/P/f (VRT and FRT alike since 2026-12-03) and a trip marker;
> plus one report PNG per quantity.
>
> **Notes:** Plan: `06_MARKDOWN\PRC029_Tests_Plan.md` section 7.1. matplotlib Figure only (no pyplot), as mod_runner's
> plots, whose colours and sizes it reuses. The played profile isn't drawn (it is at the slack, not the POC).
> The legend goes in the NE or SE corner (engine/legend.py).
> Trip: the first relay trip PSS(R)E reports ("Breaker timer timed out at TIME = ..."; its "TRIPPED AT TIME"
> line prints ******* past 100 s), from log.txt or psse_report.txt (quiet). With none, a possible trip = a
> unit's P falls below max(2 % of its P at t = 0, 0.5 MW) and stays there to the end of the run (a dip that
> recovers, e.g. momentary cessation, is not one). Whether it is a PRC-029 failure is the engineer's call.

**Imports:** [[engine.legend]], [[engine.prc.suite]], [[mod_runner.plotting.plots]], [[settings]]
**Imported by:** [[engine.mqt.plots]], [[engine.run_test]], [[gui.app]], [[mod_runner.prc.report]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `relay_trips` | 37 | [(t, what)] for every relay trip PSS(R)E reported in the step's log.txt / psse_report.txt, by time. |
| def | `find_trip` | 54 | {"t", "units", "source": "relay" / "P"} for the first trip, or None. |
| def | `possible_trip` | 63 | {"t": first time a unit's P fell to 0 for good, "units": [names], "source": "P"} or None. Units at P = 0 at |
| def | `_draw` | 85 |  |
| def | `full_length_hvrt` | 109 | True for an HVRT that ran past the default settings.PRC_T_STOP["HVRT"] (full length): plotted on log time. |
| def | `step_figure` | 114 | The step's figure: four panels, or one (quantity "V"/"Q"/"P"/"F") for a report PNG. log_x None = log time for a |
| def | `save_report_pngs` | 139 | One PNG per quantity: `PRC_<TEST>[_<LEAD/LAG>]_<V/Q/P/F>.png`. Returns the file names. |
<!-- auto:end -->

## In context

PRC step figures and report PNGs; home of [[trip-detection]].
