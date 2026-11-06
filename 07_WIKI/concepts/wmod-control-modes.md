---
type: concept
sources:
  - MOD_PSSE/06_MARKDOWN/completed/State_Estimation_Control_Modes.md
  - MOD_PSSE/04_GUI_V1/settings.py (SE_CTRL_MODES)
updated: 2026-11-06
tags: [concept, state-estimation, psse]
---
# WMOD: machine control modes

PSS®E's renewable machine control mode, chosen per machine:

| WMOD | Meaning | Where used here |
|---|---|---|
| 0 | Conventional (QT / QB) | SE option; `dyre_new` won't attach REGCA1 / REEC* / REPCA1 to a WMOD 0 machine ("is not a renewable machine") |
| 1 | Renewable, QT / QB limits | [[state-estimation-test]] default ("Renewable: Standard QT, QB Limits"); [[prc-029-1]] lead / lag; latch prediction in [[lvrt-lag-tap-guard]] |
| 2 | Renewable, +/- Q limits from WPF | units sit on their equal, opposite limits |
| 3 | Renewable, fixed Q from WPF | the [[state-estimation]] loop; MOD play-in initialization (`settings.MOD_SE_CTRL_MODE`); MQT cases |

Key fact: in **WMOD 3 PSS®E sets QT = QB = Q**. So a case saved in WMOD 3 has lost the inverters' Q limits, which is
why the SE reads QT / QB before and restores them on switching, and why an MQT Qmax / Qmin case needs a base SAV
that still has them ([[mqt-kept-cases]]). Verified on Cranberry Point 2026-10-14.

Design and PSLF mapping: [[source-state-estimation-control-modes]].
