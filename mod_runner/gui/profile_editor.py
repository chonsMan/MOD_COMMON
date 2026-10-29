#######################################################################################################################
# Title:   profile_editor.py
# Author:  Jesse Harris
# Version: v1 (shared)
# Purpose: The PRC Profiles window (toolbar button): edit the PRC-029-1 profiles (HVRT, LVRT PV / BESS, LVRT Wind,
#          HFRT, LFRT) as time / voltage / frequency tables, with a preview of the played signal.
# Notes:   Each app passes its own profiles, built-in rows, check and preview (engine\prc\suite.py: the PSLF app's
#          rows are a step table, the PSS(R)E app's are PLB breakpoints), so the format stays the app's.
#          Only profiles that differ from the built-in one are saved (user_settings.json "prc_profiles"); the app puts
#          them in a PRC-029-1 run's config, so a run (and each step's config.json) carries the profile it played.
#          Double-click a cell to edit it (Enter keeps, Esc cancels). Nothing touches the simulator.
#######################################################################################################################
import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from gui import theme

COLUMNS = (("time", "Time [s]"), ("voltage", "Voltage [p.u.]"), ("frequency", "Frequency [Hz]"))
LINE = getattr(theme, "ACCENT", "#0E7C86")


class ProfileEditor(tk.Toplevel):
    def __init__(self, master, profiles, saved, on_save, check, preview, help_text):
        """profiles: [(key, label, signal "v"/"f", built-in rows)]; saved: {key: rows} (edited ones); rows are
        [[time, voltage, frequency]] strings. check(rows) raises ValueError; preview(rows) -> [(t, V p.u., f Hz)]."""
        super().__init__(master)
        self.title("PRC-029-1 Profiles")
        self.configure(background=theme.BG)
        self.profiles = {k: (label, signal, [list(r) for r in rows]) for k, label, signal, rows in profiles}
        self.labels = {label: k for k, label, _, _ in profiles}
        self.rows = {k: [list(r) for r in (saved or {}).get(k) or rows] for k, (_, _, rows) in self.profiles.items()}
        self.kept = {k: [list(r) for r in rows] for k, rows in self.rows.items()}    # as last saved
        self.on_save, self.check, self.preview = on_save, check, preview
        self.key = profiles[0][0]
        self.cell = None                                                           # the Entry while a cell is edited
        ttk.Style(self).configure("Prof.Warn.TLabel", background=theme.BG, foreground=theme.AMBER)

        top = ttk.Frame(self, padding=(12, 10, 12, 4))
        top.pack(fill="x")
        ttk.Label(top, text="Profile", style="Section.TLabel").pack(side="left")
        self.pick = tk.StringVar(value=self.profiles[self.key][0])
        box = ttk.Combobox(top, textvariable=self.pick, values=list(self.labels), state="readonly", width=20,
                           font=theme.FONT_BOLD)
        box.pack(side="left", padx=(8, 12))
        box.bind("<<ComboboxSelected>>", lambda e: self._select(self.labels[self.pick.get()]))
        self.state = ttk.Label(top, text="", style="Hint.TLabel")
        self.state.pack(side="left")

        body = ttk.Frame(self, padding=(12, 4, 12, 4))
        body.pack(fill="both", expand=True)
        left = ttk.Frame(body)
        left.pack(side="left", fill="y")
        self.tree = ttk.Treeview(left, columns=[c for c, _ in COLUMNS], show="headings", height=16,
                                 selectmode="browse")
        for c, text in COLUMNS:
            self.tree.heading(c, text=text)
            self.tree.column(c, width=105, anchor="e")
        sb = ttk.Scrollbar(left, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.grid(row=0, column=0, sticky="ns")
        sb.grid(row=0, column=1, sticky="ns")
        left.rowconfigure(0, weight=1)
        self.tree.bind("<Double-1>", self._edit_cell)
        bar = ttk.Frame(left)
        bar.grid(row=1, column=0, columnspan=2, sticky="w", pady=(6, 0))
        for text, cmd in (("Add row", self._add), ("Delete row", self._delete), ("Reset to built-in", self._reset)):
            ttk.Button(bar, text=text, command=cmd).pack(side="left", padx=(0, 4))

        self.fig = Figure(figsize=(6.2, 3.6), tight_layout=True)
        self.canvas = FigureCanvasTkAgg(self.fig, master=body)
        self.canvas.get_tk_widget().pack(side="left", fill="both", expand=True, padx=(12, 0))

        foot = ttk.Frame(self, padding=(12, 4, 12, 10))
        foot.pack(fill="x")
        self.error = ttk.Label(foot, text="", style="Prof.Warn.TLabel", wraplength=760, justify="left")
        self.error.pack(fill="x")
        ttk.Label(foot, text=help_text, style="Hint.TLabel", wraplength=760, justify="left").pack(fill="x", pady=(4, 8))
        ttk.Button(foot, text="Close", command=self.close).pack(side="right", padx=(6, 0))
        ttk.Button(foot, text="Save", style="Accent.TButton", command=self._save).pack(side="right")
        self.protocol("WM_DELETE_WINDOW", self.close)
        self._select(self.key)

    # ------------------------------------------------------------------ table
    def _select(self, key):
        self._end_edit(keep=True)
        self.key = key
        self.pick.set(self.profiles[key][0])
        self._fill()

    def _fill(self, select=None):
        self.tree.delete(*self.tree.get_children())
        for n, row in enumerate(self.rows[self.key]):
            self.tree.insert("", "end", iid=str(n), values=row)
        if select is not None and self.tree.exists(str(select)):
            self.tree.selection_set(str(select))
            self.tree.see(str(select))
        self._changed()

    def _selected(self):
        sel = self.tree.selection()
        return int(sel[0]) if sel else None

    def _add(self):
        rows, n = self.rows[self.key], self._selected()
        n = len(rows) - 1 if n is None else n
        rows.insert(n + 1, list(rows[n]) if rows else ["0", "V0", "F0"])
        self._fill(select=n + 1)

    def _delete(self):
        n = self._selected()
        if n is not None:
            del self.rows[self.key][n]
            self._fill(select=min(n, len(self.rows[self.key]) - 1))

    def _reset(self):
        self.rows[self.key] = [list(r) for r in self.profiles[self.key][2]]
        self._fill()

    def _edit_cell(self, event):
        item, col = self.tree.identify_row(event.y), self.tree.identify_column(event.x)
        if not item or not col:
            return
        self._end_edit(keep=True)
        n, c = int(item), int(col[1:]) - 1
        x, y, w, h = self.tree.bbox(item, col)
        self.cell = ttk.Entry(self.tree, justify="right")
        self.cell.insert(0, self.rows[self.key][n][c])
        self.cell.select_range(0, "end")
        self.cell.place(x=x, y=y, width=w, height=h)
        self.cell.focus_set()
        self.cell.target = (n, c)
        self.cell.bind("<Return>", lambda e: self._end_edit(keep=True))
        self.cell.bind("<Escape>", lambda e: self._end_edit(keep=False))
        self.cell.bind("<FocusOut>", lambda e: self._end_edit(keep=True))

    def _end_edit(self, keep):
        cell, self.cell = self.cell, None
        if cell is None:
            return
        n, c = cell.target
        if keep:
            self.rows[self.key][n][c] = cell.get().strip()
        cell.destroy()
        if keep:
            self._fill(select=n)

    # ------------------------------------------------------------------ check + preview
    def _changed(self):
        label, signal, builtin = self.profiles[self.key]
        rows = self.rows[self.key]
        self.state.configure(text="Built-in profile" if rows == builtin else "Edited (differs from the built-in)")
        self.fig.clear()
        ax = self.fig.add_subplot(1, 1, 1)
        try:
            self.check(rows)
            samples = self.preview(rows)
            self.error.configure(text="")
        except ValueError as e:
            self.error.configure(text=str(e))
            samples = []
        if samples:
            t = np.asarray([s[0] for s in samples], dtype=float)
            y = np.asarray([s[1] if signal == "v" else s[2] for s in samples], dtype=float)
            ax.plot(t, y, color=LINE, linewidth=1.4)
        ax.set_xlabel("Time [s]")
        ax.set_ylabel("Voltage [p.u.]  (V0 shown as 1.0)" if signal == "v" else "Frequency [Hz]")
        ax.grid(True, alpha=0.3)
        self.canvas.draw_idle()

    # ------------------------------------------------------------------ save / close
    def _edited(self):
        return {k: rows for k, rows in self.rows.items() if rows != self.profiles[k][2]}

    def _save(self):
        self._end_edit(keep=True)
        for k, rows in self._edited().items():
            try:
                self.check(rows)
            except ValueError as e:
                self._select(k)
                messagebox.showerror("Profile not saved", f"{self.profiles[k][0]}: {e}", parent=self)
                return False
        self.on_save(self._edited())
        self.kept = {k: [list(r) for r in rows] for k, rows in self.rows.items()}
        self._changed()
        return True

    def close(self):
        self._end_edit(keep=True)
        if self.rows != self.kept:
            answer = messagebox.askyesnocancel("PRC-029-1 Profiles", "Save the changes?", parent=self)
            if answer is None or (answer and not self._save()):
                return
        self.destroy()
