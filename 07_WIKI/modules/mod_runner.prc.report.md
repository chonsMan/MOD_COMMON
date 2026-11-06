---
type: module
module: mod_runner.prc.report
area: shared
source: MOD_COMMON\mod_runner\prc\report.py
source_sha: 717ff51ffa12
updated: 2026-11-06
tags: [module, shared]
---
# mod_runner.prc.report

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\prc\report.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/prc/report.py)  ·  181 lines  ·  v3 (shared; from MOD_PSSE 04_GUI_V1 engine/prc/report.py)

> **Purpose:** PRC-029-1 Evidence Summary: put a PRC run's figures into the engineer's draft Word report, one above each
> "Simulation Results" figure caption (Figure 8-1 ... 8-16).
>
> **Notes:** Plan: `MOD_PSSE\06_MARKDOWN\PRC029_Tests_Plan.md` section 9. Simulator-free and tkinter-free; python-docx is
> imported in fill() only, so the app runs without it until a report is made. Uses the app's engine.prc.plots
> and engine.prc.suite (each app has its own), as calculator.py uses the app's settings.
> The draft is never changed: the filled copy is "`<draft>` - filled.docx" beside it (re-filling the filled copy
> writes over it). Figures and report.json (what went where) go to `<run>\report\`.
> Captions are matched as the IBR tool's docx_plots does: test (HVRT/LVRT/HFRT/LFRT), quantity (Voltage,
> Reactive Power, Real Power, Frequency) and, for HVRT/LVRT, Leading/Lagging, read from the caption text under
> the Heading 1 "Simulation Results" (found by text, not number). Only paragraphs starting "Figure" count, so
> the intro prose (also Caption style) is skipped. A picture already above a caption is replaced, not stacked.
> Figures look like the delivered reports': one quantity, titled ("Voltage for HVRT Test (Lag)"), POC only,
> 6.5 in wide, log time for a full-length HVRT. Everything else in the report (relay tables, Figures 4-x / 6-x,
> Pass/Fail) stays the engineer's.

**Imports:** [[engine.prc.plots]], [[engine.prc.suite]], [[mod_runner.plotting.plots]]
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `caption_key` | 39 | (test, quantity, condition) from a caption, e.g. "Figure 8-2: POC Reactive Power for HVRT Test (Lagging)" -> |
| def | `_text` | 54 | All text of a paragraph, fields included (caption numbers are SEQ fields; "8-1" is often a no-break hyphen). |
| def | `find_captions` | 61 | [(paragraph, caption text, key)] for every figure caption under the "Simulation Results" heading. |
| def | `step_folder` | 76 |  |
| def | `report_figure` | 80 | One quantity at the POC, titled as in the delivered reports. |
| def | `make_figures` | 103 | PNG per (test, q, cond) in keys that the run has, in `<run>\report\`. Returns ({key: (png, title, step)}, |
| def | `output_path` | 137 |  |
| def | `fill` | 142 | Fill the draft's Simulation Results figures from run_dir. Returns the report record (also saved as |
<!-- auto:end -->

## In context

PRC figures into the draft Word report ([[prc-029-1]]).
