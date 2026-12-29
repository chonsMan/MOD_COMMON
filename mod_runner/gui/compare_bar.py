#######################################################################################################################
# Title:   compare_bar.py
# Author:  Jesse Harris
# Version: v1 (shared)
# Purpose: The Plot's Compare bar: 📌 Pin (the run shown), 📂 Pin folder… (any run folder, e.g. one saved under
#          01_CLIENTS or the other app's), Compare tick, "Ref: <name>" (compact: a 📌 with it as hover text), ✕ (unpin).
# Notes:   Plan: MOD_PSLF markdowns\completed\Plot_Compare_Plan.md. The app keeps the pin in user_settings.json
#          (on_save) and redraws the figure shown when anything changes (on_change); plotting/compare.py draws the
#          reference.
#          A suite step pins its whole suite (compare.pin_target). A pinned folder that is gone is dropped when used.
#######################################################################################################################
import json
import os
import tkinter as tk
from tkinter import filedialog, ttk

import settings
from mod_runner.plotting import compare


def _name(path):
    try:
        with open(os.path.join(path, "meta.json")) as fh:
            name = json.load(fh).get("name")
    except (OSError, ValueError):
        name = None
    return name or os.path.basename(os.path.normpath(path))


def _under(path, root):
    if not root:
        return False
    try:
        return os.path.commonpath([os.path.normcase(os.path.abspath(path)),
                                   os.path.normcase(os.path.abspath(root))]) == os.path.normcase(os.path.abspath(root))
    except ValueError:      # another drive
        return False


class CompareBar(ttk.Frame):
    def __init__(self, master, get_shown, on_change, on_message, on_save, pinned=None, compact=False):
        """get_shown() -> the run folder shown (or None); on_change() redraws; on_save(path or None) keeps the pin.
        compact (the PSLF app, engineer 2026-12-21): a small 📌 whose hover text names the reference, in place of the
        "Ref: <name>" text (as the form's ? icons hold their descriptions)."""
        super().__init__(master)
        self.get_shown, self.on_change, self.on_message, self.on_save = get_shown, on_change, on_message, on_save
        self.ref = None
        self.on = tk.BooleanVar(value=False)
        ttk.Button(self, text="📌 Pin", style="Small.TButton", command=self.pin).pack(side="left", padx=1)
        ttk.Button(self, text="📂 Pin folder…", style="Small.TButton",
                   command=self.pin_folder).pack(side="left", padx=1)
        self.check = ttk.Checkbutton(self, text="Compare", variable=self.on, command=self.on_change, state="disabled")
        self.check.pack(side="left", padx=(8, 4))
        self.compact = compact
        if compact:
            from gui import theme
            self.label = tk.Label(self, text="📌", bg=theme.BG, fg=theme.MUTED, bd=0, cursor="question_arrow")
            self.tip_text = "No reference pinned"
            theme.Tip(self.label, lambda: self.tip_text)
        else:
            self.label = ttk.Label(self, text="No reference pinned", style="Hint.TLabel")
        self.label.pack(side="left", padx=(0, 4))
        self.btn_clear = ttk.Button(self, text="✕", width=3, style="Small.TButton", command=self.clear,
                                    state="disabled")
        self.btn_clear.pack(side="left")
        if pinned and os.path.isdir(pinned):
            self._set(pinned, on=False, save=False)

    # ------------------------------------------------------------------ pin / unpin
    def pin(self):
        shown = self.get_shown()
        if not shown:
            self.on_message("Compare: show a run first, then Pin.")
            return
        self._set(compare.pin_target(shown))

    def pin_folder(self):
        start = settings.CLIENTS_DIR if settings.CLIENTS_DIR and os.path.isdir(settings.CLIENTS_DIR) else None
        path = filedialog.askdirectory(parent=self, title="Run folder to compare with", initialdir=start)
        if not path:
            return
        path = os.path.normpath(path)
        if not compare.is_run_folder(path):
            self.on_message(f"Compare: {path} has no results.csv (nor a step folder with one).")
            return
        self._set(path)

    def clear(self, redraw=True):
        self.ref = None
        self.on.set(False)
        self.check.configure(state="disabled")
        self.btn_clear.configure(state="disabled")
        self._say_ref("No reference pinned", pinned=False)
        self.on_save(None)
        if redraw:
            self.on_change()

    def _set(self, path, on=True, save=True):
        self.ref = path
        outside = not (_under(path, settings.RUNS_DIR) or _under(path, settings.CLIENTS_DIR))
        if self.compact:
            self._say_ref(f"Reference: {_name(path)}" + ("  (outside the runs folders)" if outside else "")
                          + f"\n{path}", pinned=True)
        else:
            self._say_ref(f"Ref: {_name(path)}" + ("  (outside)" if outside else ""), pinned=True)
        self.check.configure(state="normal")
        self.btn_clear.configure(state="normal")
        self.on.set(on)
        if save:
            self.on_save(path)
            self.on_message(f"Compare: reference pinned, {path}")
            self.on_change()

    def _say_ref(self, text, pinned):
        """The reference's name: the label's text, or (compact) the pin's hover text, the pin dark when one is set."""
        if self.compact:
            from gui import theme
            self.tip_text = text
            self.label.configure(fg=theme.DARK if pinned else theme.MUTED)
        else:
            self.label.configure(text=text)

    # ------------------------------------------------------------------ for the app
    def active(self):
        """The pinned folder when Compare is ticked, else None (a folder that is gone is unpinned, and said)."""
        if not self.ref or not self.on.get():
            return None
        if not os.path.isdir(self.ref):
            self.on_message(f"Compare: the reference {self.ref} no longer exists; unpinned.")
            self.clear(redraw=False)        # called while a figure is being drawn
            return None
        return self.ref

    def renamed(self, old, new):
        """A run renamed in Runs: follow it when it is (or holds) the pin."""
        if not self.ref:
            return
        old_n, ref_n = os.path.normcase(os.path.normpath(old)), os.path.normcase(self.ref)
        if ref_n == old_n or ref_n.startswith(old_n + os.sep):
            self._set(os.path.normpath(new) + self.ref[len(os.path.normpath(old)):], on=self.on.get(), save=False)
            self.on_save(self.ref)
