---
type: test
sources:
  - MOD_PSSE/05_DOCS/Standards/MQT Guidelines/MISO/BPM-015-r32_Generator_Interconnection_CLEAN.pdf (Appendix I-5, pp. 174-192)
  - MOD_PSSE/04_GUI_V1/engine/mqt/plans/MISO.json
updated: 2026-11-06
tags: [test, mqt, standard, miso]
---
# MISO BPM-015 r32, Appendix I-5 (MQT)

MISO's model quality tests (effective 2025-12-15), compared with the built-in MISO plan on 2026-11-06.

General: SMIB (plant + Thevenin source); SCR 3, X/R 5 for the initial request (site-specific at GIA / COD);
non-storage Qmin = 0, Qmax = 32.87 % of rating (BESS ±32.87 %); ≥ 30 s runs, plotted 0-30 s; F, V, P, Q at the POM
in separate figures; standard library, PSS®E UDM, TSAT UDM and PSCAD overlaid.

| Test | BPM | Our plan |
|---|---|---|
| 5.1.1-1..4 Initialization | Pmax/Qmax, Pmax/Qmin, Pmin/Qmax, Pmin/Qmin (Pmin BESS only, note 48), SCR 3 | same ✓; -3 / -4 BESS only (Plant Pmin < 0) since 2026-11-06 |
| 5.1.2-1 Bolted 3LG fault | Pmax/Qmax, SCR 3, t = 10 s, 10 cycles | same ✓ |
| 5.1.3-1 SVD | Pmax/Q0, SCR 3; 1.02 pu 10-15 s, 0.98 pu 20-25 s | SCR 3 ✓ (since 2026-11-06) |
| 5.1.4-1/-2 SFD | 50 % Pmax no headroom / headroom, Q0, SCR N/A; 60.03 then 60.6 Hz; 59.97 then 59.4 Hz | no SCR ✓ (2026-11-07); low-f workbook first step 59.7 Hz ⚠ |
| 5.1.5-1 HVRT | Pmax/Qmin, SCR 3; 1.19 pu 10-11 s | SCR 3 ✓ (since 2026-11-06) |
| 5.1.6-1 LVRT | Pmax/Qmax, SCR 3; 0 pu 0.32 s, 0.25 pu 1.2 s, 0.5 pu 3 s, 0.7 pu 6 s | SCR 3 ✓ (since 2026-11-06) |
| 5.1.7-1 HFRT | Pmax/Q0, SCR N/A; +5 Hz/s for 0.36 s to 61.8 Hz | no SCR ✓ (2026-11-07) |
| 5.1.8-1 LFRT | 50 % Pmax/Q0, SCR N/A; -5 Hz/s for 0.6 s to 57 Hz | no SCR ✓ (2026-11-07) |
| 5.1.9-1..4 Protection | Pmax/Q0, SCR N/A; 1.5 pu, 0 pu, 70 Hz, 50 Hz for 10-15 s | no SCR ✓ (2026-11-07) |
| 5.1.10-1 SCR | Pmax/Q0, SCR 20 stepping down, 6-cycle bolted fault at each step | starts SCR 20 ✓; faults not built (v2 step 5) |
| 5.2.1-1 Phase angle ±25° | PSCAD only | PSCAD only ✓ |

Where 0.95 pf / 32.87 % is measured (read 2026-11-06): I-5 (p. 175) gives no location; 32.87 % = tan(acos 0.95)
as a fixed share of the continuous rating (the same Q at Pmin). Order 827 text (p. 27): 0.95 lead/lag "at the high
side of the main Generator Step Up Transformer"; wind §6.1.1.3 (p. 71): at the POI; plots at the POM. Read as Q at
the POM, as Robin's own Qmin case (−131.5 MVAr = 0.3287 × 400). Plan §13 ([[source-mqt-v2-plan]]).

Engineer, 2026-11-06: Q at the POC = MPT HV side; 32.87 % of Pmax in MW. SVD / HVRT /
LVRT default to SCR 3 (the BPM); an SCR 1000 case may still be run on them (no warning since 2026-11-07; plan §13 item 12,
[[decisions]]). Built in the MISO plan 2026-11-06 ([[engine.mqt.match]] marks the case). Plan: [[mqt-plans-and-operating-points]]; SCR: [[scr-and-zsorce]].
