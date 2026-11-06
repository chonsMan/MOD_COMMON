---
type: concept
sources:
  - MOD_PSSE/04_GUI_V1/engine/plant_tools.py
  - MOD_PSSE/04_GUI_V1/gui/channel_panel.py
  - MOD_PSSE/CLAUDE.md
updated: 2026-11-06
tags: [concept, output]
---
# Results and channels

- Channels are added **with identifiers** (`poc_v`, `g500_1_p` ...) so results never depend on channel order
  ([[engine.plant_tools]] `setup_channels`, `collect_channels`).
- `results.csv`: time + V / P / Q / F at the POC and every online unit, scaled to p.u. / MW / MVAr / Hz; same
  columns for every test ([[run-folder]]).
- `channels.csv` + `channels.json`: every channel recorded, raw PSS®E units, described; includes every STATE / VAR of
  each unit's WGEN and WELEC model (`<unit>_<model>_STATE<n>`), named from the 36.6 Model Library where known.
- Raw units (verified): machine P / Q are p.u. on the **system base** (x SBASE for MW / MVAr); bus frequency is a
  **deviation** (f = f_base x (1 + dev)); branch P / Q in MW / MVAr.
- GUI: Channels tab ([[gui.channel_panel]]): "Standard" (results.csv) and "All PSS®E channels" (channels.csv); plot
  mouse controls in [[gui.plot_interact]]; legends placed by [[engine.legend]].
