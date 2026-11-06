---
type: test
sources:
  - MOD_PSSE/04_GUI_V1/engine/registry.py
  - MOD_PSSE/CLAUDE.md
updated: 2026-11-06
tags: [test, bench]
---
# BENCH tests

Category **BENCH** (keys `debug_*`; the category used to be DEBUG): the [[mod-tests]] with the play-in fields
stripped, derived automatically in [[engine.registry]] (`_debug_fields`). For benchmarking and debugging a model
without measured data. Vreg / Freg here can also play a given `.plb` file ("Playback file" source,
`DEBUG_PLAYBACK_SOURCES`). No [[play-in-initialization]]: the SAV runs as it is.
