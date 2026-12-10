---
type: concept
sources:
  - MOD_PSSE/CLAUDE.md
  - MOD_PSSE/08_BUILD
updated: 2026-11-06
tags: [concept, build]
---
# Packaging (08_BUILD)

`08_BUILD\build.bat` builds the app with PyInstaller (`psse_test_runner.spec`) for other engineers.

- Asks "Build with MOD?"; N writes `build_options.json` `{"with_mod": false}` into the bundle
  (`settings.WITH_MOD`): no MOD category, no Calculator (its modules excluded). From source WITH_MOD is True.
- **psspy is never bundled**: loaded from the PSS®E install's `PSSPY314` at runtime ([[engine.psse_session]]).
- Frozen layout: the exes sit in `<root>\04_GUI_V1\PSSE Test Runner\` (GUI + `psse_worker.exe`,
  `settings.WORKER_CMD`); per-user config in `%APPDATA%\PSSE Test Runner`.
- `make_dist.py` also copies `MOD_PSSE\MQT_PROFILES` to `<root>\MQT_PROFILES` ([[mqt-profile-workbooks]]).

Details: [[source-psse-gui-plan]] §4.4, README "Building it for other engineers" ([[source-readme]]).
