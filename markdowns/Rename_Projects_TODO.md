# TODO: rename the projects MOD_COMMON / MOD_PSLF / MOD_PSSE → COMMON / PSLF / PSSE

Status: **not started** (engineer, 2026-12-07: "put in a todo markdown for now"). Survey done by Claude 2026-12-07:
the names appear in ~200 files (575 hits), but only the items in steps 2–4 affect whether things run.

Who does what: steps 1 and 4a–4c are the engineer's; Claude can do 2, 3, 4d and 5 once step 1 is done.

## 0. Before

- [ ] Commit and push all three repos (clean trees, so the find-and-replace in step 5 can be reviewed with `git diff`
      or undone).
- [ ] Close everything with files open in the three folders: PyCharm, Obsidian, both GUIs and their workers, PSS®E,
      terminals and Claude sessions started inside them (Windows refuses to rename a folder with open files).
- The new names are free: `PycharmProjects` has no `COMMON`, `PSLF` or `PSSE` folder (checked 2026-12-07).

## 1. Rename (engineer)

```powershell
cd C:\Users\JesseHarris\PycharmProjects
Rename-Item MOD_COMMON COMMON; Rename-Item MOD_PSLF PSLF; Rename-Item MOD_PSSE PSSE
```

## 2. Python environments (the main break)

- [ ] **mod_runner editable install.** `PSSE\.venv` and `PSLF\.venv` load `mod_runner` from the path recorded at
      install, `...\MOD_COMMON\mod_runner` (`__editable___mod_runner_0_1_0_finder.py`). Until reinstalled, both GUIs
      fail with `ModuleNotFoundError: mod_runner`. In `PSSE` and in `PSLF`:
      `.venv\Scripts\python.exe -m pip install -e ..\COMMON`
- [ ] **pip.exe and activate scripts** in all four venvs (`PSSE\.venv`, `PSLF\.venv`, `PSSE\08_BUILD\.venv`,
      `PSLF\08_BUILD\.venv`) have the old path built in (`python.exe` itself still works). Repair pip with
      `.venv\Scripts\python.exe -m pip install --force-reinstall --no-deps pip`, or always use `python -m pip`.
- [ ] `PSSE\.venv312` is unused: delete it instead of fixing it.

## 3. Code and saved data with the old names

- [ ] `PSSE\08_BUILD\psse_test_runner.spec`, `PSLF\08_BUILD\pslf_test_runner.spec`: `"..", "..", "MOD_COMMON"` →
      `COMMON` (otherwise builds fail). Same wording in both `requirements-build.txt` comments.
- [ ] `COMMON\wiki\_tools\sync_modules.py`: `os.path.join(ROOT, "MOD_PSSE"/"MOD_COMMON", ...)` (wiki sync breaks).
- [ ] `PSSE\02_WRK_DIR\01_MODELS\_se_cases\*.json`: **silent failure.** `engine\mqt\case_store.py` finds MISO cases by
      the absolute `sav` path (`os.path.isfile`, `_norm(sav) == _norm(source)`). Until fixed, every built case shows as
      missing and Run is blocked. Rewrite the paths (or rebuild the cases).
- [ ] `user_settings.json` in `PSSE\04_GUI_V1` and `PSLF\04_GUI_V3`: remembered SAV / DYR / playback / compare paths
      (stale, not fatal).
- [ ] `PSLF\03_COMMON_SCRIPTS\` (`ExtractEPC.py`, `pslf.py`, `StateEstimation_v1/v2/v3.py`, `test.py`,
      `removeDuplicateTime.py`) and `PSLF\02_WRK_DIR\_temp\` scripts: hard-coded `C:\...\MOD_PSLF\...` paths.
- [ ] `PSSE\02_WRK_DIR\_runs\_reec_tuning_Mammoth\_tools\` (Claude's scratch study, e.g. `mm_lib.py`): absolute paths.
- Leave alone: each old `_runs\...\config.json` (history; fix the paths only if re-running one headless).
- **Engineer's call:** `PSSE\00_DO_NOT_ALTER\V2_SCRIPTS\*` hard-codes `MOD_PSSE\...` paths. Claude doesn't edit that
  folder. They already point at `MOD_PSSE\V2_SCRIPTS`, which doesn't exist (the scripts moved into
  `00_DO_NOT_ALTER`), so the rename doesn't make them any worse.

## 4. Tools outside the repos

- [ ] a. **Obsidian** (engineer): the vault is registered at `...\MOD_COMMON\wiki`; open it again from
      `COMMON\wiki`.
- [ ] b. **PyCharm** (engineer): open `PSSE` and `PSLF` from the new paths, and point each project's interpreter at
      its new `.venv\Scripts\python.exe` (the saved interpreters "Python 3.12 (MOD_PSSE)" / "Python 3.9 (MOD_PSLF)"
      still use the old paths).
- [ ] c. **GitHub** (optional, engineer): repos are `chonsMan/MOD_COMMON`, `MOD_PSLF`, `MOD_PSSE`. Renaming on GitHub
      redirects the old URLs; then `git remote set-url origin <new url>` in each repo. Not renaming breaks nothing.
- [ ] d. **Claude** (Claude):
  - `~\.claude\skills\wiki\SKILL.md`: vault path and venv path.
  - Shared memory (`~\.claude\projects\C--Users-JesseHarris-PycharmProjects\memory\`): `MEMORY.md` and 11 notes name
    the old folders.
  - Each project path has its own memory folder. Copy
    `C--Users-JesseHarris-PycharmProjects-MOD-PSSE\memory\psse-gui-project.md` and
    `...-MOD-PSLF\memory\pslf-machine-setup.md` to the new projects' memory folders (`...-PycharmProjects-PSSE`,
    `...-PSLF`). Old sessions won't show in `/resume` from the new folders.
  - `PSSE\.claude\skills\mqt-check\` (`SKILL.md`, `mqt_check.py`) and `PSSE\.claude\skills\wrap-up\SKILL.md`: wording
    only (`mqt_check.py` builds its paths relatively).

## 5. Docs (scripted replace)

- [ ] `MOD_COMMON` → `COMMON`, `MOD_PSLF` → `PSLF`, `MOD_PSSE` → `PSSE` across the three `CLAUDE.md` files, the wiki
      (`wiki`), the Training guide, `PARITY.md`, the `markdowns` plans, `04_GUI_V3\README.md`, and code comments /
      headers. Skip `00_DO_NOT_ALTER`, `01_CLIENTS`, `05_DOCS`, `_runs`, `08_BUILD\dist`, `.venv*`, `.git`.
- Don't rename: the `mod_runner` package (every import would change) or the app's "MOD" category (MOD-026/027).
  Neither is a folder name.
- [ ] Also update the git remote URLs in docs only if the GitHub repos were renamed (4c).
- [ ] Wiki: `/wiki ingest` afterwards so `log.md` records the rename.

## 6. Verify

- [ ] `.venv\Scripts\python.exe -c "import mod_runner; print(mod_runner.__file__)"` in `PSSE` and `PSLF` shows the
      `COMMON` path.
- [ ] Both GUIs start; one headless run (`run_worker.py <config.json>`) completes.
- [ ] MISO checklist shows its built cases as found (not missing).
- [ ] `/wiki` and `wiki\_tools\sync_modules.py` run; the `mqt-check` skill runs.
- [ ] Optional: one build (`08_BUILD\build.bat`).
- [ ] When done, move this file to `markdowns\completed\`.
