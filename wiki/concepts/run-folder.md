---
type: concept
sources:
  - MOD_PSSE/04_GUI_V1/engine/run_test.py (header)
updated: 2026-11-06
tags: [concept, output]
---
# Run folder

Every run writes `02_WRK_DIR\_runs\<YYYYmmdd_HHMMSS>_<test>_<case>\` ([[engine.run_test]] `make_run_dir`):

| File | What |
|---|---|
| `config.json` | Inputs exactly as run: `{"test": "<key>", "values": {...}}`. Re-runnable headless ([[run-headless]]). |
| `log.txt` | Everything printed, PSS®E's own output included (teed by [[run_worker]]). |
| `results.csv` | Time + V / P / Q / F at the POC and every online unit; same columns for every test. |
| `meta.json` | PPC info, units, channel map, playback, play-in initialization, t = 0 check, status. |
| `initialized.sav` | Case state-estimated to the play-in ([[play-in-initialization]]). |
| `vreg.plb` / `freg.plb` + `<dyr>_playback.dyr` | Generated grid step ([[plbvf1-playback]]). |
| `ffwd.plb` + `<dyr>_playback.dyr` | Feed forward: copy of the form's `.plb` ([[feed-forward]]). |
| `tie_lines.sav` | Vreg Step: POC-slack lines at the form's R / X / B. |
| `run.out` | PSS®E channel output. |
| `plot.png`, `units.png` | Report-size figure; every unit + POC. |
| `channels.csv` + `channels.json` | Every channel, raw PSS®E units, described ([[results-and-channels]]). |

Suites nest step folders inside one run: PRC `00_base` .. `08_lfrt` + `prc_summary.json` ([[prc-029-1]]); MQT
`00_case_<op>` + `NN_<test id>` + `mqt_summary.json` + `plan.json` ([[mqt]]). The Runs panel
([[mod_runner.gui.runs_panel]]) lists, renames, keeps and deletes runs. Special folders under `_runs`:
`_se_cache`, `_mqt_cases`, `_inspect`, `_se_stage`, `_diagram` ([[workspace-and-folders]]).
