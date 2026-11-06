---
type: module
module: gui.bus_panel
area: app
source: MOD_PSSE\04_GUI_V1\gui\bus_panel.py
source_sha: 36653c5f4e5e
updated: 2026-11-06
tags: [module, app]
---
# gui.bus_panel

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\bus_panel.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/bus_panel.py)  ·  41 lines  ·  v1

> **Purpose:** Buses tab beside the Plot: every bus in the State Estimation form's SAV (number, name, kV, type, V, angle,
> machines), to help pick or change the POM and regulated buses.
>
> **Notes:** Filled from the se_stage event (engine/network.py bus_table), so it shows the case as saved: not re-solved.

**Imports:** nothing in the wiki
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `BusPanel` | 18 |  |
<!-- auto:end -->

## In context

Buses tab for picking the POM ([[pom-branch]], [[state-estimation-test]]).
