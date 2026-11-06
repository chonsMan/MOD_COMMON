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
| 5.1.1-1..4 Initialization | Pmax/Qmax, Pmax/Qmin, Pmin/Qmax, Pmin/Qmin (Pmin BESS only), SCR 3 | same ✓ |
| 5.1.2-1 Bolted 3LG fault | Pmax/Qmax, SCR 3, t = 10 s, 10 cycles | same ✓ |
| 5.1.3-1 SVD | Pmax/Q0, SCR 3; 1.02 pu 10-15 s, 0.98 pu 20-25 s | SCR **1000** ⚠ |
| 5.1.4-1/-2 SFD | 50 % Pmax no headroom / headroom, Q0, SCR N/A; 60.03 then 60.6 Hz; 59.97 then 59.4 Hz | SCR 3; low-f workbook first step 59.7 Hz ⚠ |
| 5.1.5-1 HVRT | Pmax/Qmin, SCR 3; 1.19 pu 10-11 s | SCR **1000** ⚠ |
| 5.1.6-1 LVRT | Pmax/Qmax, SCR 3; 0 pu 0.32 s, 0.25 pu 1.2 s, 0.5 pu 3 s, 0.7 pu 6 s | SCR **1000** ⚠ |
| 5.1.7-1 HFRT | Pmax/Q0, SCR N/A; +5 Hz/s for 0.36 s to 61.8 Hz | SCR 1000 ✓ |
| 5.1.8-1 LFRT | 50 % Pmax/Q0, SCR N/A; -5 Hz/s for 0.6 s to 57 Hz | SCR 1000 ✓ |
| 5.1.9-1..4 Protection | Pmax/Q0, SCR N/A; 1.5 pu, 0 pu, 70 Hz, 50 Hz for 10-15 s | SCR 1000 ✓ |
| 5.1.10-1 SCR | Pmax/Q0, SCR 20 stepping down, 6-cycle bolted fault at each step | starts SCR 20 ✓; faults not built (v2 step 5) |
| 5.2.1-1 Phase angle ±25° | PSCAD only | PSCAD only ✓ |

Open (the engineer's call): SVD / HVRT / LVRT on SCR 3 (BPM) or 1000 (Robin's report); Qmax / Qmin as 32.87 % vs
inverter limits ([[decisions]]). Plan: [[mqt-plans-and-operating-points]]; SCR: [[scr-and-zsorce]].
