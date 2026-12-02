---
type: module
module: mod_runner.network
area: shared
source: MOD_COMMON\mod_runner\network.py
source_sha: 95655077cceb
updated: 2026-12-02
tags: [module, shared]
---
# mod_runner.network

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\network.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/network.py)  ·  62 lines  ·  v1 (shared)

> **Purpose:** Find the tie-lines between the POC and the slack bus (Vreg Step sets them so the route totals the form's
> R/X/B: tie_line_shares)
>
> **Notes:** Simulator-free (shared by the PSLF and PSS(R)E Test Runners): each app reads its in-service lines (no
> transformers) and changes the ones returned here. Plan: `MOD_PSLF\06_MARKDOWN\completed\Grid_Playback_Plan.md`.

**Imports:** nothing in the wiki
**Imported by:** [[engine.network]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `_hops` | 13 |  |
| def | `tie_lines` | 24 | Lines on the shortest route(s) from poc_bus to slack_bus, every parallel circuit included. |
| def | `tie_line_shares` | 48 | The tie-lines (tie_lines) with each one's share of the route totals: {line: (z_share, b_share)}. |
<!-- auto:end -->

## In context

POC-slack tie-line route for Vreg ([[mod-tests]]).
