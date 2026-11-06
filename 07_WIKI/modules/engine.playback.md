---
type: module
module: engine.playback
area: app
source: MOD_PSSE\04_GUI_V1\engine\playback.py
source_sha: d2c22592c8c1
updated: 2026-11-06
tags: [module, app]
---
# engine.playback

<!-- auto:start -->
**Source:** [MOD_PSSE\04_GUI_V1\engine\playback.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_PSSE/04_GUI_V1/engine/playback.py)  ·  250 lines  ·  v1 (replaces OG_SCRIPTS\_playback\plb_template.xlsx)

> **Purpose:** Vreg / Freg grid steps: write a .plb (single step, Excel profile, or a given .plb) and a run-local DYR
> that plays it back with PLBVF1 at the slack machine
>
> **Notes:** PLBVF1 (36.6 Model Library, generator models):
> IBUS 'PLBVF1' ID  Vflag Fflag 'name'  Vscale fscale Tv Tf /
> .plb rows: time voltage frequency (time increasing). Vscale = 1 for p.u. or the base kV for kV;
> fscale = 1 for p.u. or the base frequency for Hz. Name &lt;= 12 characters, no extension, file in the
> working folder (the worker runs in the run folder).
> The library describes an offset (first sample - initial value), but on 36.6 the samples are played as
> absolute values of the source voltage behind the slack machine's ZSORCE, so the profile is written from
> that source voltage (slack_source_v) / the base frequency (see prepare).
> PLBVF1 is a generator model: the slack's GENCLS (and any PLBVF1 already in the DYR) is commented out.
> Feed forward (Vref / Fref Step, prepare_feed_forward): the step is applied to the plant controller as usual
> while PLBVF1 plays a measured POC voltage (Vref) or frequency (Fref) from the user's .plb, as-is (absolute
> values, no shift). Plan: `06_MARKDOWN\completed\Feed_Forward_Plan.md`.

**Imports:** [[engine.psse_session]], [[mod_runner.playback]], [[settings]]
**Imported by:** [[engine.disturbances]], [[engine.mqt.suite]], [[engine.prc.suite]], [[engine.run_test]], [[gui.test_form]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `slack_source_v` | 32 | (E, V, ZSORCE): the solved slack's source voltage /V + ZSORCE * I/ (p.u.), its bus voltage /V/ and its ZSORCE |
| def | `v0_note` | 47 | Log text for V0: the source voltage, and the bus voltage when ZSORCE puts them apart. |
| def | `write_plb` | 54 | rows = [(t, value)]; signal "v" puts value in the voltage column (f = 1.0 p.u.), "f" in the frequency |
| def | `_records` | 63 | Split DYR lines into records: [(first line index, last line index, tokens)]. '@!' lines are comments, |
| def | `write_playback_dyr` | 82 | Copy dyr_in to dyr_out, comment out the slack's GENCLS and every PLBVF1, and append the PLBVF1 record. |
| def | `missing_plb` | 111 | [(bus, name)] of the DYR's active PLBVF1 records whose .plb is not in folder (PSS(R)E ignores those models). |
| def | `read_plb` | 124 | Rows of a .plb as an (n, 3) array: time, voltage, frequency. Raises ValueError on anything unusable. |
| def | `_resolve` | 139 |  |
| def | `_profile` | 143 | (rows, description): voltage rows in p.u., frequency rows in Hz, re-based onto slack_vpu (the slack's source |
| def | `prepare` | 177 | Write `<run>\vreg.plb` or freg.plb and `<run>\<dyr>_playback.dyr`. Returns (dyr path, record for meta.json). |
| def | `prepare_feed_forward` | 214 | Feed forward: copy the form's .plb to `<run>\ffwd.plb` and write `<run>\<dyr>_playback.dyr` playing its voltage |
<!-- auto:end -->

## In context

[[plbvf1-playback]] for Vreg / Freg and [[feed-forward]]; `slack_source_v` is the verified source-voltage rule.
