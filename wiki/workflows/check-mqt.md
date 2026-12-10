---
type: workflow
sources:
  - MOD_PSSE/.claude/skills/mqt-check/SKILL.md
updated: 2026-11-06
tags: [workflow, mqt, dev]
---
# Check MQT after a change (/mqt-check)

Claude Code skill `/mqt-check` (`MOD_PSSE\.claude\skills\mqt-check`): runs MQT tests headless on Robin ES (preset)
or a given SAV / DYR into a scratch folder, summarizes each step (case POM P / Q / V, status, time, trip), compares
with an earlier run (`--baseline`: status + results.csv max |d|), and deletes what it made.

```
.venv\Scripts\python.exe .claude\skills\mqt-check\mqt_check.py --preset robin --tests 5_1_3_svd --out <scratch>\a
```

Robin references (2026-11-06): SCR3 Pmax/Qmax POM 400.0 MW, +126.3 MVAr, 1.0000 pu; SCR1000 Pmax/Q0 400.0 MW,
0.0 MVAr, 1.0001 pu; a second run reuses both [[mqt-kept-cases]] (0.0 s) with identical results. See [[mqt]].
