---
type: module
module: engine.plot_bus
area: app
source: MOD_PSSE\04_GUI_V1\engine\plot_bus.py
source_sha: 8ea4185b95b1
updated: 2026-12-02
tags: [module, app]
---
# engine.plot_bus

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\plot_bus.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/plot_bus.py)  ·  70 lines  ·  v1

> **Purpose:** The bus whose voltage and frequency a PRC / MQT step figure draws (engineer, 2026-11-11): the POC (POM from
> bus), or any bus the run recorded: every bus's `BUS<n>_V` / `BUS<n>_F` channel (plant_tools.setup_channels), or,
> in a run from before those, each unit's terminal voltage and bus frequency (results.csv).
>
> **Notes:** No psspy, no tk (the worker's plot.png and the GUI's Plot dropdown both use it). Auto = the slack bus when
> the step's SCR is on the line at the slack (meta "scr_on_line", settings.SCR_AT_LINE), else the POC.

**Imports:** nothing in the wiki
**Imported by:** [[engine.mqt.plots]], [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `choices` | 17 | {bus number: (label, v column source, f column source)}, the POC bus first. A source is ("results", column) or |
| def | `auto` | 42 | The bus Auto draws: the slack bus when the SCR is on the line at the slack, else None (the POC). |
| def | `with_bus` | 49 | df with poc_v / poc_f replaced by bus's (df.attrs["bus_label"] names it); df itself for the POC or None. |
<!-- auto:end -->

## In context

Which bus a PRC / MQT step figure draws V and f at (engineer, 2026-11-11): the POC, or any bus the run recorded; Auto = the slack bus when the step's SCR is on the slack line (module header). See [[mqt]], [[scr-and-zsorce]].
