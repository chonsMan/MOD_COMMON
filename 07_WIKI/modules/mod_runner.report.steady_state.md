---
type: module
module: mod_runner.report.steady_state
area: shared
source: MOD_COMMON\mod_runner\report\steady_state.py
source_sha: a569876b4a3a
updated: 2026-12-02
tags: [module, shared]
---
# mod_runner.report.steady_state

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\report\steady_state.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/report/steady_state.py)  ·  423 lines

> **Purpose:** CHECK (never change) the steady-state tables of an existing Word report against the SAV (and model file):
> "Generator Parameters in Load Flow Model"  (Table 4-1) vs SAV generators
> "Branch Parameters in Load Flow Model"     (Table 4-2) vs SAV transformers / line sections
> "... Standard Library Models ..."          (Table 4-3) vs the DYD / DYR models     (only with a model file)
> Shared by both apps; each app's `07_REPORT_TABLES\steady_state_check.py` passes its SAV reader (PSLF / psspy)
> and model-file reader to main().
> Rules:   - Every value is compared at the number of decimals the report shows (0.033782 vs SAV rounded to 6 dp).
> - Report names (e.g. CRMBT1) are linked to SAV generators through Table 4-1: Generator ID + Base MVA
> + Base kV pick one online SAV generator. Table 4-2 rows are then checked only against the elements on
> that generator's path to the grid (slack bus), so two identical pad-mounts can't be confused. Rows for
> "ALL" / "---" are checked against elements shared by every generator's path.
> - Table 4-1: Pmax/Pmin from the SAV; Qmax = sqrt(Mbase^2 - Pmax^2), Qmin = -Qmax (the reports' footnote).
> With sav_q_ok (PSS(R)E) the SAV's own Qmax / Qmin (QT / QB) is accepted too.
> - Table 4-2: transformers use Zps converted from Tbase to the row's MVA base (default 100); sections are on
> the system base. A row may also match consecutive line sections summed (an equivalent collector).
> - Table 4-3: a model's MVA base is its record's mva / mvab; with mva_from_sav (PSS(R)E) also the MBASE of
> the machine the record is on.
> SAV dict: {"sbase", "buses": [{bus, name, kv, type (0 = slack)}], "gens": [{bus, id, st, mbase, pmax, pmin,
> qmax, qmin}], "secs": [{from, to, ck, st, r, x, b}], "xfmrs": [{from, to, ck, st, tbase, r, x, tert}]}.
> Design notes: `MOD_PSLF\06_MARKDOWN\Steady_State_Report_Tables.md`

**Imports:** [[mod_runner.report.tables]]
**Imported by:** nothing in the wiki

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `branch_edges` | 43 | In-service branches as edges; sections of one branch (same from/to/ck) are summed. |
| def | `path_to_slack` | 62 | Edges on the shortest path start -> slack, in order from the generator (None if not connected). |
| def | `describe` | 87 |  |
| def | `candidates` | 91 | (label, r, x, b, tbase) options on a path: single elements of the kind, plus summed runs of sections. |
| def | `closest` | 111 | (n_matching_values, error, name, values on the row's base) of the best candidate, or None. |
| def | `decimals` | 125 |  |
| def | `num` | 132 |  |
| def | `same` | 137 | True when value rounded to the decimals shown equals the shown number. |
| def | `as_shown` | 143 |  |
| def | `find_tables` | 149 |  |
| def | `cell_lines` | 162 |  |
| def | `read_table` | 166 | (header texts, rows of cell-text lists). vMerge continuation cells take the value above; rows with a |
| def | `column` | 186 |  |
| def | `check_generators` | 194 | Returns {report name: SAV generator} for the rows that could be linked. |
| def | `check_branches` | 260 |  |
| def | `check_models` | 339 | records from the app's model-file reader. With sav, a record's MVA base may also be its machine's MBASE. |
| def | `main` | 379 | steady_state_check command line: REPORT SAV [--dyd/--dyr FILE] [--save-json JSON]. |
<!-- auto:end -->

## In context

Check steady-state tables of [[report-tab]] (Tables 4-1..4-3 vs the SAV); the SAV reader comes from the app (PSS®E: psspy in a temporary folder, swing bus = slack, transformer RXACT / RX1-2ACT on SBASE). PSS®E-only options: `sav_q_ok` (Table 4-1 Qmax / Qmin may equal the SAV's own limits, as Wing's do) and `mva_from_sav` (Table 4-3 Base MVA may be the machine's MBASE). Table 4-2 also reads a "Branch" name column, finds the unit in the label when there's no Generator column (GT1), and matches names ignoring spaces / hyphens.
