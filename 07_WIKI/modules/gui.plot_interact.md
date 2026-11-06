---
type: module
module: gui.plot_interact
area: app
source: MOD_PSSE\04_GUI_V1\gui\plot_interact.py
source_sha: c1d698df3d02
updated: 2026-11-06
tags: [module, app]
---
# gui.plot_interact

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\plot_interact.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/plot_interact.py)  ·  154 lines  ·  v1 (copied from the PSLF GUI, 04_GUI_V3)

> **Purpose:** Mouse controls for the embedded plot (replaces the matplotlib toolbar):
> move            cursor: vertical line on every panel, a dot on each trace with "time, value" above it
> wheel           zoom time around the mouse (all panels together, so they stay aligned)
> Ctrl + wheel    zoom the y axis of the panel under the mouse
> wheel on y axis zoom that panel's y axis (mouse over its tick labels, left of the plot)
> drag (left)     zoom box: its time range goes to all panels, its y range to the panel dragged in; the
> "time, value" readouts are hidden while the button is held down
> double-click    reset the view
>
> **Notes:** Every panel's x axis is time, so time zooms are applied to all of them. Cursor artists are animated and
> drawn with blitting, so moving the mouse doesn't redraw the traces. An image (the Diagram) gets zoom
> only: no cursor or readout.

**Imports:** nothing in the wiki
**Imported by:** [[mod_runner.gui.plot_panel]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `PlotInteractor` | 25 |  |
<!-- auto:end -->

## In context

Mouse cursor and zoom on plots ([[results-and-channels]]).
