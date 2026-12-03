---
type: module
module: gui.overlay_window
area: app
source: MOD_PSSE\04_GUI_V1\gui\overlay_window.py
source_sha: 0b2cb866a84c
updated: 2026-12-04
tags: [module, app]
---
# gui.overlay_window

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\gui\overlay_window.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/gui/overlay_window.py)  ·  393 lines  ·  v1

> **Purpose:** The Overlays window (MQT form's Overlay Files…, MQT v2 plan section 6.5): which PSCAD and TSAT file goes
> with each test of a region, with each file's offset, assigned by hand and kept per project in
> `02_PLAY_IN\MQT\overlays.json` (mod_runner/overlays.py). Where plots start is the MQT form's Start, for every
> trace (engineer, 2026-12-03: the per-file start is gone).
>
> **Notes:** One row per test of the region (run or not; engine/mqt/plan.tests). A file's list is its folder's files
> (`02_PLAY_IN\MQT\PSCAD`, `\TSAT`), the ones another row uses marked ●, and last "Add a file…" (one from anywhere,
> copied into that folder, engineer 2026-11-12). A row needing attention shows one short
> amber note (file gone, changed since assigned, a signal that doesn't look like p.u. / Hz, POC channels not
> found by name: choose channels…); … beside a file picks its channels per quantity. Nothing is guessed:
> no file is matched by name (engineer, 2026-11-11). A file picked again is assigned again (its size and date
> now). Save writes overlays.json and calls on_save (the app redraws the step shown and its run's plot.png);
> Close without Save changes nothing. A missing mhi.psout is said once, at the top.

**Imports:** [[engine.mqt.plan]], [[gui.theme]], [[mod_runner.overlays]]
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_num` | 34 |  |
| class | `OverlayWindow` | 39 |  |
| class | `ChannelDialog` | 343 | Modal: for the POC and the POI, the channel of each quantity (by name, none, or any channel of the file). |
<!-- auto:end -->

## In context

The MQT Overlays window: which PSCAD / TSAT file goes with each test, kept per project in `02_PLAY_IN\MQT\overlays.json` and read by [[mod_runner.overlays]] (header of `gui/overlay_window.py`). See [[mqt]].
