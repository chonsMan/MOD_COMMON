---
type: concept
sources:
  - MOD_PSSE/CLAUDE.md (Verified facts)
  - MOD_PSSE/04_GUI_V1/engine/network.py
  - MOD_PSSE/04_GUI_V1/engine/plant_tools.py
updated: 2026-11-06
tags: [concept, network]
---
# POM branch, POC and MPT

- **POM** (point of measurement) branch: where P / Q are measured. Normally from the plant controller's ICONs
  M+1, M+2, M+3 (monitored branch from / to bus and circuit id; [[ppc-families]]); overridable on the form under
  Advanced (POM from / to bus, ck: `plant_tools.apply_pom_override`).
- **POC** values in results: V and f at the POM **from** bus; P and Q on the **branch**.
- [[engine.network]] `find_pom` finds the POM branch, the MPT(s) and the units' regulated bus from the case alone
  (no DYR needed) for the [[state-estimation-test]] and MQT cases.
- **MPT** (main power transformer): the transformer onto the slack's kV. Its tap is moved in full lag / lead
  ([[state-estimation]]). Gotcha: a 2-winding transformer's winding 1 is `atrnint` WIND1NUMBER, not FROMNUMBER
  (the lower bus number); with FROMNUMBER the SE moved SBESS1's and IdahoWind's taps the wrong way (2026-10-20).
- The Buses tab that listed the SAV's buses is gone (`gui/bus_panel.py` deleted in the working tree, seen 2026-12-02).
