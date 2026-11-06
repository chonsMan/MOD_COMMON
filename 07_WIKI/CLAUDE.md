---
type: schema
sources:
  - Karpathy, LLM Wiki idea file (gist 442a6bf5, 2026-04-04)
updated: 2026-11-06
tags: [schema]
---
# Wiki schema: MOD_PSSE knowledge base

Rules for Claude (or any LLM agent) maintaining this wiki. The engineer reads it in Obsidian; Claude writes it. The
pattern is Andrej Karpathy's "LLM Wiki" (gist, April 2026): raw sources -> a compiled, interlinked markdown wiki ->
this schema. Skill: `/wiki` (`~/.claude/skills/wiki`).

## Layers

1. **Raw sources (read only, never edited from here):** the MOD_PSSE repo (`..\..\MOD_PSSE`): code in `04_GUI_V1`,
   `03_COMMON_SCRIPTS`, `08_BUILD`; docs in `06_MARKDOWN` and `CLAUDE.md`; reference PDFs in `05_DOCS`. Also the
   shared package `..\mod_runner` (MOD_PSSE imports it). Never: `00_DO_NOT_ALTER`, `01_CLIENTS` client data,
   `02_WRK_DIR` runs, `MQT_PROFILES` workbooks (read only), the IBR Test Tool (read only, out of scope).
2. **The wiki (this folder):** Claude owns it. The engineer reads it, asks questions, and may correct pages.
3. **This schema:** changed together with the engineer.

## Layout

| Folder / file | What goes there |
|---|---|
| `index.md` | Catalog of every page: link + one-line summary, by section. Read it first for any question. |
| `log.md` | Append-only: `## [YYYY-MM-DD] ingest|query|lint | title`, then 1-5 lines. Newest at the bottom. |
| `overview.md` | MOD_PSSE in one page: what, who for, how the pieces fit. |
| `decisions.md` | Dated decisions (who, when, why), newest first, each linking the page it shapes. |
| `concepts/` | Domain and design ideas: one idea per page (state estimation, POM branch, PLBVF1, SCR ...). |
| `tests/` | What each test / category does for the engineer (MOD, BENCH, PRC-029-1, MQT ...). |
| `workflows/` | How-tos: run, run headless, add a test, build, check MQT, wrap up. |
| `modules/` | One page per Python module. Top block generated (`_tools/sync_modules.py`), below it hand-written. |
| `sources/` | One summary page per raw document (plan docs, README, standards). |
| `answers/` | Good answers to the engineer's questions, filed back so they compound. |
| `_tools/` | `sync_modules.py` (module pages), `lint.py` (health check). |

## Page rules

- File names: kebab-case for hand pages (`state-estimation.md`); dotted module path for modules
  (`engine.mqt.cases.md`). Names are unique across folders (Obsidian links by name).
- Frontmatter on every page: `type` (concept / test / workflow / module / source / answer / hub), `sources` (raw
  paths, relative to PycharmProjects, plus section numbers), `updated` (YYYY-MM-DD), `tags`.
- Link with `[[page-name]]` (or `[[page-name|text]]`). Every page links at least one other and is linked from
  `index.md`. Link a module page whenever code is named.
- Windows paths and `<placeholders>` go in backticks (markdown eats `\_` and hides `<tags>`).
- Facts come from the raw sources; say where (file and section / function). Dated engineer decisions keep the
  date and "engineer". Verified PSS®E facts keep the case and date they were verified on.
- Plain words, the engineer's terms (POM, POC, MPT, WMOD, ZSORCE, Pmax / Qmax). Short pages beat long ones;
  split when a page grows past ~150 lines.
- Generated blocks (`<!-- auto:start -->` .. `<!-- auto:end -->`) are never hand-edited.

## Operations

**Ingest** (a raw source changed or is new: a commit, a plan doc, a new standard):
1. Read it (for code: `git -C ..\..\MOD_PSSE log` / `diff` since the last ingest in `log.md`).
2. `..\..\MOD_PSSE\.venv\Scripts\python.exe _tools\sync_modules.py` for code changes.
3. Update every page the change touches: the module pages' "In context", concepts, tests, workflows,
   `decisions.md`, the source page. Prefer extending a page over making a new one; rewrite summaries, don't append.
4. Add new pages to `index.md`. Append one `log.md` entry.

**Query:** read `index.md`, then the pages, then the raw source if the wiki is thin or might be stale (check a
module page's `source_sha` with `sync_modules.py --check`). Answer with links to pages and files. If the answer is
worth keeping, file it in `answers/` and link it from the pages it explains and from `index.md`.

**Lint:** `..\..\MOD_PSSE\.venv\Scripts\python.exe _tools\lint.py` (broken links, orphans, pages missing from the
index, out-of-date module pages, missing frontmatter). Then read for: contradictions between pages, claims a newer
source replaced, concepts named without a page, "_To write_" placeholders. Fix or list them; log the pass.
