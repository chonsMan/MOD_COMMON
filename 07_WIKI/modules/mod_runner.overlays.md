---
type: module
module: mod_runner.overlays
area: shared
source: MOD_COMMON\mod_runner\overlays.py
source_sha: 6b5e4c42b7e8
updated: 2026-12-04
tags: [module, shared]
---
# mod_runner.overlays

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\overlays.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/overlays.py)  ·  270 lines  ·  v1 (shared)

> **Purpose:** PSCAD (.psout) and TSAT (.csv) results drawn over an MQT step (PSS(R)E MQT v2 plan section 6): read a file's
> V / P / Q / f signals with the location each measures (POC, POI or the units), and keep which file belongs
> to which test (overlays.json, assigned by hand).
>
> **Notes:** No psspy, no tk (the PSLF app can use it). Ideas from the IBR Test Tool's PscadOverlay.py / TsatOverlay.py.
> PSCAD: the Main page's Output Channel blocks (mhi.psout), a name read once (Robin wires F_HV twice). TSAT:
> the header is the first row starting "Time"; the metadata block above it is kept (its sign-convention line is
> shown in the Overlays window). Every channel is kept (channel names, for the choice); a signal is a channel
> whose name gives its quantity (PSCAD: the first letter P / Q / V / F; TSAT: the words) and whose name has no
> cmd / ref / grid (set-points, not measurements). Location from the name: poc -> POC, poi -> POI, inv -> the
> units; none (F_HV) -> the POC. A location's quantity not found by name is picked by the engineer
> (channels {"poc_v": name, ...}, "" = none); nothing is guessed.
> Unit check: V mid-point outside 0.5-1.5 p.u., or f neither near the base frequency nor near 1 p.u. (a
> mid-point under 10 is p.u., scaled to Hz as the IBR tool; near = within F_NEAR), is said; the file is still
> drawn.
> Read once per file version (path, size, mtime) for the session. thin() keeps a trace's min / max per bucket
> for drawing (1 ms PSCAD data: 100,000 points), in memory only.
> overlays.json (in the play-in's MQT folder): `{"<region>/<test` id>": {"pscad": {...}, "tsat": {...}}}, each
> {"file" (relative to its folder, PSCAD or TSAT beside overlays.json), "size", "mtime" (when assigned),
> "offset" (s added to the file's time), "channels"}. No per-file start since 2026-12-03 (the app's one plot
> start cuts every trace; an older file's "start" is dropped when the window saves).

**Imports:** nothing in the wiki
**Imported by:** [[engine.mqt.plots]], [[gui.app]], [[gui.overlay_window]]

| | Name | Line | First docstring line |
|---|---|---|---|
| class | `OverlayError` | 50 | A file that can't be read (the message says why). |
| class | `MissingPsout` | 54 | mhi.psout isn't installed: said once by the caller. |
| class | `Overlay` | 59 |  |
| def | `read_pscad` | 71 | Every Output Channel on the PSCAD file's Main page (run 0). |
| def | `read_tsat` | 94 | A TSAT result CSV: the header is the first row whose first cell starts with "Time". |
| def | `read` | 120 | read_pscad / read_tsat, once per file version for the session. Raises OverlayError (MissingPsout). |
| def | `quantity` | 138 | "v" / "p" / "q" / "f" from a channel's name, or None (not a signal, or a set-point). |
| def | `location` | 148 | "poc", "poi" or "units" from a channel's name; one with none of them (F_HV) goes with the POC. TSAT: the words |
| def | `by_name` | 155 | `{"<loc>_<q>`": channel name} found by name (the first channel of each). |
| def | `chosen` | 165 | `{"<loc>_<q>`": channel name}: by name, with the engineer's choice laid over ("" = none). A chosen channel no |
| def | `_mid` | 177 |  |
| def | `signals` | 182 | `{"<loc>_<q>`": (time, values)}: f in Hz (a p.u. channel, mid-point &lt; 10, scaled by f_base). |
| def | `check` | 193 | Short notes on what looks wrong: a V or f whose mid-point isn't p.u. / Hz, the POC's V / P / Q / f not found. |
| def | `thin` | 209 | (t, y) cut to at most 2 x buckets points for drawing: each bucket's min and max, in time order, so spikes |
| def | `folder` | 227 | The source's folder: PSCAD or TSAT beside overlays.json. |
| def | `files` | 232 | The file names in the source's folder, sorted. |
| def | `load` | 241 | `{"<region>/<test` id>": {"pscad": {...}, "tsat": {...}}}; {} when there is none (or it can't be read). |
| def | `save` | 251 |  |
| def | `entry` | 257 | An assignment: the file (relative to its folder) with its size and date now. |
| def | `state` | 264 | "gone", "changed" (size or date since assigned) or "" (as assigned). |
<!-- auto:end -->

## In context

Reads PSCAD (.psout) and TSAT (.csv) results drawn over an MQT step and keeps which file belongs to which test (overlays.json); no psspy, no tk (module header). Window: [[gui.overlay_window]]; see [[mqt]].
