---
type: module
module: mod_runner.report.plots
area: shared
source: MOD_COMMON\mod_runner\report\plots.py
source_sha: 645b0c9c9ba8
updated: 2026-12-02
tags: [module, shared]
---
# mod_runner.report.plots

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\report\plots.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/report/plots.py)  ·  283 lines

> **Purpose:** Put each run's plot.png into the matching figure of the results section of an EXISTING Word report
>
> **Usage:** `..\.venv\Scripts\python` report_plots.py REPORT.docx RUNS_DIR -o OUT.docx   (each app's thin wrapper)
>
> **Notes:** - Shared by the PSLF and PSS(R)E apps (run folders have the same config.json / results.csv / meta.json).
> - Plot entries = picture paragraphs followed by a "Figure ..." caption, inside the Heading 1 section whose
> title has "Results". Their count must equal the number of runs (folders with config.json + plot.png);
> otherwise nothing is written.
> - Runs are matched to figures by caption, not by order:
> "... voltage `<step` | change | set-point change> from A kV to B kV ..."
> -> mod026 run, POC V at the start / end of the run
> "... frequency `<step` | step change | reference step> from 60 Hz to X Hz ... charging / discharging"
> -> mod027 run, its f_ref / f_step and the sign of its
> initial POC P
> "... no-disturbance ..." / "flat run"         -> flat_run
> Tiebreaks, never exclusions: "regulated bus" -> a Vreg / Freg run, "reference" / "set-point" -> Vref /
> Fref; a caption naming only PV (or only BESS) prefers a run whose folder name doesn't name the other.
> - The old picture is replaced (same width, height from the new plot's aspect ratio); its media file is
> dropped once nothing refers to it.
> - Writes a new file; refuses to write over the input or a file that is open in Word.

**Imports:** [[mod_runner.report.tables]]
**Imported by:** nothing in the wiki

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `results_figures` | 44 | [(picture paragraph, caption text)] in the Heading 1 section whose title has 'Results'. |
| def | `caption_kind` | 68 | (kind, values) from a caption: ('voltage', (A, B) kV), ('frequency', (X Hz, 'charging'/'discharging'/None)), |
| def | `find_runs` | 85 | Run folders (config.json + plot.png) in folder, or in its 'runs' subfolder. |
| def | `run_info` | 96 | {name, dir, kind, test, v0, v1 (kV), f (Hz), p0 (MW)} from the run's config.json, meta.json and results.csv. |
| def | `score` | 124 | Distance between a caption and a run (lower = better); None = can't be this run. |
| def | `_named` | 142 |  |
| def | `hint_penalty` | 146 | Tiebreaks from the caption's wording (never exclusions): Vreg / Freg vs Vref / Fref, PV vs BESS. |
| def | `match` | 158 | {figure index: run index}, best captions first; exits with the reasons if any figure is left without a run. |
| def | `png_size` | 181 |  |
| def | `replace_picture` | 187 | Point the paragraph's picture at rid; keep its width, set its height from size (w, h in pixels). |
| def | `main` | 201 |  |
<!-- auto:end -->

## In context

Add plots… of [[report-tab]]: each saved run's `plot.png` into the Results figure whose caption matches it ([[run-folder]] gives config.json / results.csv / meta.json; the same in both apps). Since 2026-12-02 it reads the PSS®E reports' wording ("regulated bus voltage change", "voltage reference set-point change", "frequency step change") and uses tiebreaks: Vreg vs Vref, PV vs BESS (run folder name).
