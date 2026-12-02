---
type: module
module: mod_runner.gui.icons
area: shared
source: MOD_COMMON\mod_runner\gui\icons.py
source_sha: 8f424b805fb5
updated: 2026-12-02
tags: [module, shared]
---
# mod_runner.gui.icons

<!-- auto:start -->
**Source:** [MOD_COMMON\mod_runner\gui\icons.py](file:///C:/Users/JesseHarris/PycharmProjects/MOD_COMMON/mod_runner/gui/icons.py)  ·  34 lines  ·  v1 (shared)

> **Purpose:** Small button icons drawn with Pillow, for glyphs Tk can't render reliably
>
> **Notes:** Tk on Windows draws "⚙" (U+2699) from a fallback font that looks like a flower, so the Settings button
> uses gear_icon() instead (engineer, 2026-11-13). Keep a reference to the returned image (e.g. on the
> widget) or Tk drops it.

**Imports:** nothing in the wiki
**Imported by:** [[gui.app]]

| | Name | Line | First docstring line |
|---|---|---|---|
| def | `gear_icon` | 15 | Anti-aliased gear as an ImageTk.PhotoImage (drawn 4x, then downsampled). |
<!-- auto:end -->

## In context

Pillow-drawn button icons for glyphs Tk draws badly (the Settings gear, engineer 2026-11-13; module header). Used by [[gui.app]].
