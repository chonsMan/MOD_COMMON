---
type: module
module: mod_runner.report
area: shared
source: MOD_COMMON\mod_runner\report\__init__.py
source_sha: 7299e7764c4a
updated: 2026-12-04
tags: [module, shared]
---
# mod_runner.report

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\report\__init__.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/report/__init__.py)  ·  5 lines


**Imports:** nothing in the wiki
**Imported by:** nothing in the wiki

<!-- auto:end -->

## In context

The Report tab's Word side, shared by both apps since 2026-12-02 ([[report-tab]]). Each app's `07_REPORT_TABLES` scripts are thin wrappers that pass what needs the simulator: the model-file reader (PSLF DYD, PSS®E DYR), the SAV reader (PSLF / psspy) and the catalogue. Modules: [[mod_runner.report.tables]], [[mod_runner.report.steady_state]], [[mod_runner.report.plots]]; the tab is [[mod_runner.gui.report_panel]]. Part of [[mod_runner-package]].
