---
type: module
module: mod_runner.report.tables
area: shared
source: MOD_COMMON\mod_runner\report\tables.py
source_sha: 063152c9c26c
updated: 2026-12-02
tags: [module, shared]
---
# mod_runner.report.tables

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\report\tables.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/report/tables.py)  ·  403 lines

> **Purpose:** Check / refresh model parameter tables in an EXISTING Word report from a model file (PSLF DYD or PSS(R)E
> DYR). Shared by both apps; each app's `07_REPORT_TABLES\report_tables.py` passes its own model-file reader
> and catalogue folder to main().
>
> **Notes:** - read_models(path) -> [(model, bus, id, {key_lower: value_str}), ...] in file order.
> - Catalogue (`catalogue/<model>.json`) = labels, descriptions, number format, per-unit display. Source of truth
> for names; values always come from the model file. "also": other model names using the same catalogue
> (PSS(R)E user-model forms, e.g. REGCAU1); a param's "alt_labels": other row labels accepted as that
> parameter and left as they are (e.g. "PfFlag" for PFflag).
> - Tables are found by caption ("`<MODEL>` ... Parameters" or "Parameters ... `<model>`", any case, not
> "Limits"), never by position.
> - Value columns are the cells after Label / Description. Columns headed Provided / OEM / Manufacturer are
> never touched. One value column: every record's value in it (stacked "value (n)" when they differ). One
> column per record (e.g. "PV | BESS"): column i = record i in file order. Otherwise the table is skipped.
> - update is surgical: rewrites only value cells whose text changes, fixes labels that differ from the
> catalogue, inserts rows for parameters missing from a table. Never deletes rows (reports them instead).
> - Writes a new file; refuses to write over the input or a file that is open in Word.
> Design notes: `MOD_PSLF\06_MARKDOWN\completed\Report_Table_Generator.md`, `MOD_PSSE\06_MARKDOWN\Report_Tab_Plan.md`

**Imports:** nothing in the wiki
**Imported by:** [[mod_runner.report.plots]], [[mod_runner.report.steady_state]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `load_catalogue` | 40 |  |
| def | `fmt` | 50 | Model-file value as shown in the report: at least min_dec decimals, never fewer than the file wrote. |
| def | `expected_rows` | 61 | {label: (param, [line, ...])}; a line is (text, unit_number or None for a single shared value). |
| def | `text` | 101 |  |
| def | `find_tables` | 105 | {CAPTION: tbl} for tables whose preceding caption names the model and 'Parameters', either order, any case |
| def | `row_cells` | 122 |  |
| def | `shown_lines` | 127 |  |
| def | `set_value_cell` | 131 | Rewrite the value cell paragraphs, keeping the first paragraph's pPr and first run's rPr. |
| def | `set_cell_text` | 160 |  |
| def | `numbers` | 167 |  |
| def | `value_columns` | 171 | [(cell index, header text)] of the value columns to check; None when the table has no data rows. |
| def | `process_table` | 189 | cols = [(cell index, column name, {label: (param, lines)}), ...]: what each checked value column should show. |
| def | `locked` | 310 |  |
| def | `main` | 320 | report_tables command line: check / update REPORT MODELFILE [-o OUT] [--models ...]. |
<!-- auto:end -->

## In context

Check / Update parameter tables of [[report-tab]]. Moved from PSLF `report_tables.py` (2026-12-02); PSLF output was checked identical before / after on Crimson and Shallow Basket. Added for PSS®E reports: value columns (Provided / OEM never checked; one column per DYR record, "PV | BESS", in DYR order), `also` / `caption_re` (user-model forms such as REGCAU1, PLNTBU1, REAX4BU1 share the library model's table), `alt_labels` (GT1's "PfFlag", Wing's "Tlag"), and exponent values (`0.20000E-01`). Gotcha kept from PSLF: a table with an unrecognized row (Wing's "Rrpwer") gets no rows inserted.
