---
type: concept
sources:
  - MOD_PSSE/06_MARKDOWN/MQT_V2_Plan.md §12, §13
updated: 2026-11-06
tags: [concept, mqt, history]
---
# MQT kept cases (removed 2026-11-06)

History. From 2026-11-05 to 2026-11-06 an MQT run built each operating point's case itself (`engine\mqt\cases.py`,
a `00_case_<op id>` step: state estimation of the base SAV to the point's P / Q / V, then the slack ZSORCE for its
SCR) and kept it in `_runs\_mqt_cases\<base SAV name>\<point>.sav` for later runs (**Rebuild cases** to redo them).

The engineer replaced it (2026-11-06, plan §13): the cases are made by hand with the [[state-estimation-test]]
(SCR list, flat run, summary, [[engine.se_cases]]), and an MQT run takes the loaded SAV as it is, with
[[engine.mqt.match]] noting a test whose expected case differs ([[mqt]], [[decisions]]). Removed in §13 step (d) after
every built MISO test ran on hand-made Robin cases. The MQT tab ([[gui.mqt_panel]]) still lists an older run's
`00_case_<op id>` steps. Lessons kept: ZSORCE is dynamics only, so the SCR never changes the state estimation
([[scr-and-zsorce]]); a SAV saved in WMOD 3 has QT = QB ([[state-estimation]]).
