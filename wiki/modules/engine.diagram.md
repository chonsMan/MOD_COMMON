---
type: module
module: engine.diagram
area: app
source: MOD_PSSE\04_GUI_V1\engine\diagram.py
source_sha: 5cc33bd9275c
updated: 2026-11-06
tags: [module, app]
---
# engine.diagram

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\diagram.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/diagram.py)  ·  85 lines  ·  v1

> **Purpose:** Slider diagram (.sld) -> PNG, for the GUI's Diagram button.
>
> **Notes:** PSS(R)E's diagram APIs only work in its own GUI ("the active Slider Diagram in the GUI", API manual), so
> this file is run BY psse36.exe:  psse36.exe -embed -pyfile diagram.py -argstr "`<sav>|<sld>|<png>`"
> (-embed: no window; Program Operation Manual 3.2.1). The GUI imports only command() from it; psspy is
> imported in export() only.
> export(): case(sav) as saved (not solved), opendiagfile(sld), bus locations (exportbuslocfile_2, Cartesian,
> diagram units) -> bounding box + margin -> exportimagefile_3 (PNG). Its scale is inverse: 1.0 gives about
> PX_PER_UNIT px per diagram unit, so scale = box size / target px. Falls back to exportimagefile (the visible
> area at the default window size, ~870 px wide) if the bus locations can't be read or no file appears.
> Verified on Scatter Wash, 2026-10-19 (scale 0.5 -> 1786 x 653 px). exportimagefile_2 with default
> arguments and sliderPy.GetActiveDocument() crash psse36.exe in this mode: not used.
> Everything is logged to `<png>.log` (psse36.exe has no console).

**Imports:** nothing in the wiki
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `command` | 26 | Command line that makes PSS(R)E write png from sav + sld. |
| def | `_bus_box` | 33 | (top, right, bottom, left) of the bus locations in a Cartesian .loc file, or None. |
| def | `export` | 50 |  |
<!-- auto:end -->

## In context

The [[diagram]] tool. Runs inside psse36.exe, not the worker; the GUI imports only `command()`.
