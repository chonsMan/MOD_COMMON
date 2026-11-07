---
type: concept
sources:
  - MOD_PSSE/04_GUI_V1/engine/mqt/cases.py
  - MOD_PSSE/06_MARKDOWN/MQT_V2_Plan.md §12
updated: 2026-11-06
tags: [concept, mqt, state-estimation]
---
# MQT kept cases (made once per SAV)

**Off by default since 2026-11-06** (MQT form **Use loaded SAV**; the full Robin run on hand-made cases passed 2026-11-06, so it is removed in plan §13 (d) on the engineer's go-ahead): the engineer makes the cases by hand with [[state-estimation]]
(SCR / X/R / MFO added) and an MQT run uses the loaded SAV as it is. This page describes the code until then.

Engineer, 2026-11-05: build each operating point's case once per base SAV and reuse it; a DYR change must never
force new cases. Code: [[engine.mqt.cases]]; plan [[source-mqt-v2-plan]] §12.

- Kept as `02_WRK_DIR\_runs\_mqt_cases\<base SAV name>\<point name>.sav` (`/` -> `-`, e.g.
  `SCR3 Pmax-Qmax.sav`) + `.sav.json` (how it was built: `se_key`, `scr_source`, `built`, the SE result).
- **Match:** base SAV (path, size, mtime), P0 / Q / V0, POM branch, SE settings (`se_key`) and the SCR source
  (base / MFO + X/R). The DYR is never part of it.
- A matching case is **copied by the runner itself** (`cases.use_kept`), no worker, no PSS®E start (~14 s saved
  per case on Robin).
- No match but another kept case has the same `se_key` (same P / Q / V, different SCR): its state estimation is
  reused and only ZSORCE is set ([[scr-and-zsorce]]), so **one SE per P / Q / V**.
- Else: the full [[state-estimation]] on the base SAV (WMOD 3, Qmax / Qmin = every unit at its SAV QT / QB), then
  ZSORCE. Only converged cases are kept.
- **Rebuild cases** (form, off by default): `rebuild_after` = the run's start; cases kept before then are made
  again.
- A Qmax / Qmin point stops with the reason when an adjusted unit has QT = QB: the base SAV was saved in WMOD 3
  ([[wmod-control-modes]]), e.g. `Robin_SCR1000_P50Q0V.sav`. Use a base SAV with the inverters' Q limits
  (Robin: `Robin_SCR1000.sav`).
- MQT tab notes: "(kept case)" / "(SE shared)" ([[gui.mqt_panel]]).

Checked on Robin ES 2026-11-05/06: first run 2 SEs for 3 cases; again all kept, results identical. Re-check with
[[check-mqt]].
