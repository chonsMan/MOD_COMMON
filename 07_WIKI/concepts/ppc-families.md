---
type: concept
sources:
  - MOD_PSSE/04_GUI_V1/engine/plant_tools.py (header)
  - MOD_PSSE/04_GUI_V1/engine/disturbances.py (header)
  - MOD_PSSE/CLAUDE.md (Verified facts)
updated: 2026-11-06
tags: [concept, models, psse]
---
# Plant controller (PPC) families

Detected by [[engine.plant_tools]] `detect_ppc` into a `PpcInfo` (all instances; the first is the primary for the
POM branch, Vref0 and plots).

| Family | Models | Where it lives | Addressed by |
|---|---|---|---|
| `repca` | REPCA1, REPCAU1, REPCTA1, REPCC | the unit's WAUX model | unit bus + id: `change_wnmod_var` |
| `plntbu` | PLNTB1, PLNTBU1, HPLNTDU | a bus model on a plant bus, reached through each unit's WAUX (REAX4BU1, REAXDU ...) whose ICON M is that bus | bus + model: `change_cctbusomod_var` |

**VARs (1-based, both families):** VAR 1 = Vref (absolute p.u.), VAR 3 = Freq_ref (p.u. deviation; Fref step sets
`1 - f_ref / f_base`), VAR 4 = Plant_ref (p.u. on `PpcInfo.mva`; MQT Pref). Steps: [[engine.disturbances]].
**ICONs:** M = regulated bus, M+1 / M+2 = monitored branch, M+3 = circuit id ([[pom-branch]]).

- PLNTBU1 is the 36.6 library's PLNTB1 (36.3) in user-model form (`'USRBUS' 'PLNTBU1'`); treated as one model
  (engineer 2026-11-03).
- A plant can have several instances (EdSan Edwards: one HPLNTDU per unit): every step goes to all of them.
- **Controller MVA base** (`PpcInfo.mva`, for [[calculator]] and Pref): REPCA family = the unit's MBASE; PLNTB1 /
  PLNTBU1 = CON J+27 (0 = system base); HPLNTDU = CON J+57 (0 = sum of its units' MBASE). Verified 2026-10-20 on
  E4, E1B, S1, Gemini.
- Units' WGEN (e.g. REGCA1) and WELEC (e.g. REECC1) models get all their STATEs / VARs recorded for debugging
  ([[results-and-channels]]). REEC CONs used by the [[lvrt-lag-tap-guard]]: Vdip = J, Vup = J+1, Imax = J+27
  (REECA1) / J+23 (REECC1).

Model library PDFs: `MOD_PSSE\05_DOCS\PSSE Dynamic Models`.
