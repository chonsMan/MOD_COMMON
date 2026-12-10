---
type: workflow
sources:
  - MOD_PSSE/.claude/skills/wrap-up/SKILL.md
updated: 2026-11-06
tags: [workflow, dev]
---
# Wrap up a session (/wrap-up)

Claude Code skill `/wrap-up` (`MOD_PSSE\.claude\skills\wrap-up`), the engineer's "my machine may shut down"
routine: update the plan doc's status, the README, `CLAUDE.md`, memory (and this wiki: an ingest pass), delete
scratch runs, then commit only the work's own files to the current branch (explicit paths; never `00_DO_NOT_ALTER`
deletions or client folders; never push). Protected folders are also guarded by a Claude Code hook
(`~/.claude/hooks/protect_paths.py`): [[workspace-and-folders]].
