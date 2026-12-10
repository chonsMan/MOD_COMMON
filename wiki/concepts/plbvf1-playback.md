---
type: concept
sources:
  - MOD_PSSE/04_GUI_V1/engine/playback.py (header)
  - MOD_PSSE/CLAUDE.md (Verified facts)
updated: 2026-11-06
tags: [concept, playback, psse]
---
# PLBVF1 grid playback

How a test drives the grid's voltage / frequency: PLBVF1, a **generator model** placed on the slack machine, plays
a `.plb` file of `time voltage frequency` rows ([[engine.playback]]).

- Record: `IBUS 'PLBVF1' ID Vflag Fflag 'name' Vscale fscale Tv Tf /`. Name ≤ 12 characters, no extension; the
  file must be in the working folder (the worker chdirs into the run folder: [[two-process-architecture]]).
- The slack's GENCLS (and any PLBVF1 already in the DYR) is commented out in a run-local `<dyr>_playback.dyr`;
  the original DYR is never changed.
- **Verified fact (don't "fix"):** on 36.6 the samples are played as **absolute** values (the library's offset note
  didn't hold), and the voltage is the **source voltage behind the slack's ZSORCE**, not the slack bus voltage.
  Generated profiles therefore start at |V + ZSORCE·I| (`playback.slack_source_v`). On Mammoth Solar (2026-11-03,
  ZSORCE 0.2 + j1.0 on 273 MVA) the source was 0.9906 with the bus at 1.0; a profile from the bus voltage stepped
  the plant at t = 0.
- Users: Vreg / Freg Step ([[mod-tests]]: single step, Excel profile, or a given `.plb` in BENCH), [[feed-forward]],
  [[prc-029-1]] profiles, [[mqt]] playback tests (every GENCLS but the slack's commented out; relays kept).
- With the slack as a Thevenin source, its ZSORCE sets the grid strength: [[scr-and-zsorce]].
