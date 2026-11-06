---
type: test
sources:
  - MOD_PSSE/04_GUI_V1/engine/diagram.py
updated: 2026-11-06
tags: [test, tool]
---
# Diagram

The Diagram button turns a slider diagram (`.sld`) into a PNG beside it ([[engine.diagram]]). Slider APIs only work
inside psse36.exe, so it runs `psse36.exe -embed -pyfile diagram.py -argstr "<sav>|<sld>|<png>"` (no window) and
logs to `<png>.log`. `exportimagefile_3` with a bounding box from the bus locations (its SCALE is inverse: 1.0 ≈
96 px per diagram unit); `exportimagefile_2` with defaults and `sliderPy.GetActiveDocument()` crash in this mode.
Verified on Scatter Wash 2026-10-19. The only thing ever written into `01_MODELS`
([[workspace-and-folders]]).
