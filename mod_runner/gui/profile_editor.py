#######################################################################################################################
# Title:   profile_editor.py
# Author:  Jesse Harris
# Version: v1 (shared)
# Purpose: The PRC Profiles window (toolbar button): edit the PRC-029-1 profiles (HVRT, LVRT PV / BESS, LVRT Wind,
#          HFRT, LFRT) as time / voltage / frequency tables, with a preview of the played signal. The PSS(R)E app's MQT
#          Profiles window is the same editor with its own title, columns per profile and a region choice.
# Notes:   Each app passes its own profiles, built-in rows, check and preview (engine\prc\suite.py: the PSLF app's
#          rows are a step table, the PSS(R)E app's are PLB breakpoints), so the format stays the app's.
#          Only profiles that differ from the built-in one are saved (user_settings.json "prc_profiles"); the app puts
#          them in a PRC-029-1 run's config, so a run (and each step's config.json) carries the profile it played.
#          Double-click a cell to edit it (Enter keeps, Esc cancels). Nothing touches the simulator.
#          Optional (defaults = the PRC window): title; columns {key: ((column, heading), ...)}; groups {key: group}
#          (a first choice, e.g. the region, that narrows the profile list); check / preview as {key: function};
#          texts {"same", "differs", "reset": the state / reset button wording, "save_is_builtin": True when Save
#          writes the source itself, so what's saved becomes what the rows are compared with}. on_save may raise
#          ValueError: the message is shown and nothing counts as saved.
#          on_overwrite(key, rows) (the PSS(R)E MQT window, engineer 2026-11-11): adds the Overwrite Excel button,
#          which, after a confirmation, writes the shown profile's rows into its source (the region workbook) for
#          good; they become its built-in rows, and on_save gets the saved edits without it. Save alone never
#          touches the source. It may raise ValueError (e.g. the workbook is open in Excel).
#######################################################################################################################
import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from gui import theme

COLUMNS = (("time", "Time [s]"), ("voltage", "Voltage [p.u.]"), ("frequency", "Frequency [Hz]"))
# signal -> preview y label; the y value is the preview sample's [2] for "f", else its [1]
YLABELS = {"v": "Voltage [p.u.]  (V0 shown as 1.0)", "f": "Frequency [Hz]", "p": "Pref [MW]", "fault": "Fault applied",
           "scr": "SCR", "": ""}
LINE = getattr(theme, "ACCENT", "#0E7C86")


class ProfileEditor(tk.Toplevel):
    def __init__(self, master, profiles, saved, on_save, check, preview, help_text, title="PRC-029-1 Profiles",
                 columns=None, groups=None, group_label="Region", texts=None, on_overwrite=None):
        """profiles: [(key, label, signal (YLABELS), built-in rows)]; saved: {key: rows} (edited ones); rows are
        lists of strings, [time, voltage, frequency] unless columns says otherwise. check(rows) raises ValueError;
        preview(rows) -> [(t, V p.u., f Hz)]; either may be a {key: function}."""
        super().__init__(master)
        self.name = title
        self.title(title)
        self.columns = columns or {}
        self.texts = dict({"same": "Built-in profile", "differs": "Edited (differs from the built-in)",
                           "reset": "Reset to built-in", "save_is_builtin": False}, **(texts or {}))
        self.groups = groups or {}
        self.configure(background=theme.BG)
        self.profiles = {k: (label, signal, [list(r) for r in rows]) for k, label, signal, rows in profiles}
        self.labels = {(self.groups.get(k), label): k for k, label, _, _ in profiles}
        self.rows = {k: [list(r) for r in (saved or {}).get(k) or rows] for k, (_, _, rows) in self.profiles.items()}
        self.kept = {k: [list(r) for r in rows] for k, rows in self.rows.items()}    # as last saved
        self.on_save, self.check, self.preview, self.on_overwrite = on_save, check, preview, on_overwrite
        self.key = profiles[0][0]
        self.cell = None                                                           # the Entry while a cell is edited
        ttk.Style(self).configure("Prof.Warn.TLabel", background=theme.BG, foreground=theme.AMBER)

        top = ttk.Frame(self, padding=(12, 10, 12, 4))
        top.pack(fill="x")
        self.group = tk.StringVar(value=self.groups.get(self.key) or "")
        if self.groups:
            ttk.Label(top, text=group_label, style="Section.TLabel").pack(side="left")
            names = list(dict.fromkeys(self.groups[k] for k, _, _, _ in profiles))
            gbox = ttk.Combobox(top, textvariable=self.group, values=names, state="readonly", width=10,
                                font=theme.FONT_BOLD)
            gbox.pack(side="left", padx=(8, 16))
            gbox.bind("<<ComboboxSelected>>", lambda e: self._select(self._in_group()[0]))
        ttk.Label(top, text="Profile", style="Section.TLabel").pack(side="left")
        self.pick = tk.StringVar(value=self.profiles[self.key][0])
        width = max(20, *(len(label) for label, _, _ in self.profiles.values()))
        self.box = ttk.Combobox(top, textvariable=self.pick, state="readonly", width=width, font=theme.FONT_BOLD)
        self.box.pack(side="left", padx=(8, 12))
        self.box.bind("<<ComboboxSelected>>",
                      lambda e: self._select(self.labels[(self.groups.get(self.key), self.pick.get())]))
        self.state = ttk.Label(top, text="", style="Hint.TLabel")
        self.state.pack(side="left")

        body = ttk.Frame(self, padding=(12, 4, 12, 4))
        body.pack(fill="both", expand=True)
        left = ttk.Frame(body)
        left.pack(side="left", fill="y")
        self.tree = ttk.Treeview(left, show="headings", height=16, selectmode="browse")
        sb = ttk.Scrollbar(left, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.grid(row=0, column=0, sticky="ns")
        sb.grid(row=0, column=1, sticky="ns")
        left.rowconfigure(0, weight=1)
        self.tree.bind("<Double-1>", self._edit_cell)
        bar = ttk.Frame(left)
        bar.grid(row=1, column=0, columnspan=2, sticky="w", pady=(6, 0))
        for text, cmd in (("Add row", self._add), ("Delete row", self._delete), (self.texts["reset"], self._reset)):
            ttk.Button(bar, text=text, command=cmd).pack(side="left", padx=(0, 4))

        self.fig = Figure(figsize=(6.2, 3.6), tight_layout=True)
        self.canvas = FigureCanvasTkAgg(self.fig, master=body)
        self.canvas.get_tk_widget().pack(side="left", fill="both", expand=True, padx=(12, 0))

        foot = ttk.Frame(self, padding=(12, 4, 12, 10))
        foot.pack(fill="x")
        self.error = ttk.Label(foot, text="", style="Prof.Warn.TLabel", wraplength=760, justify="left")
        self.error.pack(fill="x")
        if help_text:       # "" = no note (the PSS(R)E MQT window)
            ttk.Label(foot, text=help_text, style="Hint.TLabel", wraplength=760, justify="left").pack(fill="x",
                                                                                                   pady=(4, 8))
        else:
            ttk.Frame(foot, height=8).pack(fill="x")
        ttk.Button(foot, text="Close", command=self.close).pack(side="right", padx=(6, 0))
        ttk.Button(foot, text="Save", style="Accent.TButton", command=self._save).pack(side="right")
        if on_overwrite:
            ttk.Button(foot, text="Overwrite Excel…", command=self._overwrite).pack(side="left")
        self.protocol("WM_DELETE_WINDOW", self.close)
        self._select(self.key)

    # ------------------------------------------------------------------ table
    def _in_group(self):
        """Keys of the profiles in the group picked (every key when there are no groups)."""
        return [k for k in self.profiles if self.groups.get(k) == (self.group.get() if self.groups else None)]

    def _fn(self, fn, key):
        return fn[key] if isinstance(fn, dict) else fn

    def _select(self, key):
        self._end_edit(keep=True)
        self.key = key
        self.group.set(self.groups.get(key) or "")
        self.box.configure(values=[self.profiles[k][0] for k in self._in_group()])
        self.pick.set(self.profiles[key][0])
        cols = self.columns.get(key, COLUMNS)
        self.tree.configure(columns=[c for c, _ in cols])
        for c, text in cols:
            self.tree.heading(c, text=text)
            self.tree.column(c, width=105, anchor="e")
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
        blank = ["0", "V0", "F0"] if self.key not in self.columns else [""] * len(self.columns[self.key])
        rows.insert(n + 1, list(rows[n]) if rows else blank)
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
        self.state.configure(text=self.texts["same"] if rows == builtin else self.texts["differs"])
        self.fig.clear()
        ax = self.fig.add_subplot(1, 1, 1)
        try:
            self._fn(self.check, self.key)(rows)
            samples = self._fn(self.preview, self.key)(rows)
            self.error.configure(text="")
        except ValueError as e:
            self.error.configure(text=str(e))
            samples = None
        if samples:
            t = np.asarray([s[0] for s in samples], dtype=float)
            y = np.asarray([s[2] if signal == "f" else s[1] for s in samples], dtype=float)
            ax.plot(t, y, color=LINE, linewidth=1.4)
        elif samples is not None:
            ax.text(0.5, 0.5, "Nothing to preview: the values are used as they are.", ha="center", va="center",
                    transform=ax.transAxes, color=theme.MUTED)
        ax.set_xlabel("Time [s]")
        ax.set_ylabel(YLABELS.get(signal, ""))
        ax.grid(True, alpha=0.3)
        self.canvas.draw_idle()

    # ------------------------------------------------------------------ save / close
    def _edited(self):
        return {k: rows for k, rows in self.rows.items() if rows != self.profiles[k][2]}

    def _save(self):
        self._end_edit(keep=True)
        for k, rows in self._edited().items():
            try:
                self._fn(self.check, k)(rows)
            except ValueError as e:
                self._select(k)
                messagebox.showerror("Profile not saved", f"{self.profiles[k][0]}: {e}", parent=self)
                return False
        try:
            self.on_save(self._edited())
        except ValueError as e:
            messagebox.showerror("Profile not saved", str(e), parent=self)
            return False
        if self.texts["save_is_builtin"]:
            self.profiles = {k: (label, signal, [list(r) for r in self.rows[k]])
                             for k, (label, signal, _) in self.profiles.items()}
        self.kept = {k: [list(r) for r in rows] for k, rows in self.rows.items()}
        self._changed()
        return True

    def _overwrite(self):
        """Write the shown profile's rows into its source (on_overwrite), after a confirmation: it can't be undone."""
        self._end_edit(keep=True)
        k = self.key
        label, signal, builtin = self.profiles[k]
        rows = [list(r) for r in self.rows[k]]
        if rows == builtin:
            messagebox.showinfo(self.name, f"{label}: the rows are the workbook's already.", parent=self)
            return
        try:
            self._fn(self.check, k)(rows)
        except ValueError as e:
            messagebox.showerror("Excel not overwritten", f"{label}: {e}", parent=self)
            return
        if not messagebox.askyesno("Overwrite Excel", f"Overwrite the workbook {label} with the {len(rows)} rows "
                                   "shown here?\n\nThis changes the Excel file for good, for everyone who uses it. "
                                   "It can't be undone.", icon="warning", default="no", parent=self):
            return
        try:
            self.on_overwrite(k, rows)
        except ValueError as e:
            messagebox.showerror("Excel not overwritten", str(e), parent=self)
            return
        self.profiles[k] = (label, signal, rows)
        self.kept[k] = [list(r) for r in rows]
        self.on_save({key: r for key, r in self.kept.items() if r != self.profiles[key][2]})
        self._changed()

    def dirty(self):
        """Changes not saved yet."""
        self._end_edit(keep=True)
        return self.rows != self.kept

    def close(self):
        self._end_edit(keep=True)
        if self.rows != self.kept:
            answer = messagebox.askyesnocancel(self.name, "Save the changes?", parent=self)
            if answer is None or (answer and not self._save()):
                return
        self.destroy()
