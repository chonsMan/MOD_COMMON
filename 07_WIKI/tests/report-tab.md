---
type: test
sources:
  - MOD_PSSE/06_MARKDOWN/completed/Report_Tab_Plan.md
  - MOD_PSSE/06_MARKDOWN/PSSE_Test_Runner_README.md (Report tab)
  - MOD_PSSE/07_REPORT_TABLES/report_tables.py
  - MOD_PSSE/07_REPORT_TABLES/steady_state_check.py
  - MOD_COMMON/mod_runner/report/
updated: 2026-12-02
tags: [test, tool, mod, report]
---
# Report tab

Checks an **existing** MOD-026 / 027 Word report against the model files and puts saved runs' plots into it. Ported
from the PSLF Test Runner on 2026-12-02 as one shared copy ([[mod_runner.report]], tab
[[mod_runner.gui.report_panel]]); in PSS®E builds with MOD only ([[packaging]]). Design and as-built:
[[source-report-tab-plan]].

| Button | Tool (`07_REPORT_TABLES`) | Does |
|---|---|---|
| Check parameter tables | `report_tables.py check` | "`<MODEL>` … Model Parameters" tables vs the DYR ([[mod_runner.report.tables]]) |
| Update parameter tables… | `report_tables.py update -o` | writes a new `.docx`: changed values, label case, missing rows; never deletes |
| Check steady-state tables | `steady_state_check.py` | Tables 4-1 / 4-2 / 4-3 vs the SAV (psspy, temp folder) and DYR ([[mod_runner.report.steady_state]]) |
| Add plots… | `report_plots.py` | each run's `plot.png` into the matching Results figure ([[mod_runner.report.plots]], [[run-folder]]) |

Each button runs in the worker (`{"tool": ..., "args": [...]}`, [[run_worker]] `run_tool`; [[two-process-architecture]]),
the GUI marks it `tool:<name>` ([[gui.app]] `_launch_tool`).

**DYR reading.** A DYR never names its values, so `catalogue\<MODEL>.json` gives every position a name (`icons` then
`cons`, from the 36.6 Model Library text) and the report labels / descriptions (GT1 / GT2 / Wing wording). 31 models:
REGCA1, REECA1, REECB1, REECC1, REPCA1 (+ REPCAU1, REPCTA1), PLNTB1 (+ PLNTBU1), REPCC, HPLNTDU, REAXB1 (+ REAX4BU1,
REAX3BU1), REAXDU and all 21 wind models; the user-model forms REGCAU1 / REECAU1 / REECCU1 use their library model.
Bus-level models (USRBUS, PLNTB1) have no machine id ([[ppc-families]]). A record whose value count (or USR header
ni / nc) doesn't fit its catalogue is reported and not read; client DYRs hit this twice (a REECC1 variant with 6
ICONs, GT1's doubled REAX4BU1 header). Relay tables (VTGTPAT / FRQTPAT) aren't checked yet.

**Report layouts PSS®E reports add** (all handled in the shared code, PSLF output unchanged): a "Provided" column
(never checked), one value column per unit ("PV1 | BESS1": column i = DYR record i), labels other than the manual's
(`alt_labels`), Table 4-2 with a "Branch" column and the unit named in the label, Table 4-1 Qmax / Qmin equal to the
SAV's own limits, Table 4-3 Base MVA = the machine MBASE.

What it found on the examples (2026-12-02): Wing REPCA1 Qmax typed "0. 380"; GT2 REAX4BU1 Kp1 0.7184 vs DYR 0.7814;
Wing's REGCA1 table uses old PSLF labels (Rrpwer, Vtmax, Qmin, Xe).
