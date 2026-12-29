#######################################################################################################################
# Title:   report_panel.py
# Purpose: "MOD" tab (was "Report"), shared by the PSLF and PSS(R)E apps: run the app's 07_REPORT_TABLES tools on an existing Word
#          report
#            Check parameter tables      report_tables.py check   REPORT MODELFILE
#            Update parameter tables…    report_tables.py update  REPORT MODELFILE -o NEW   (never overwrites the report)
#            Check steady-state tables   steady_state_check.py    REPORT SAV [--dyd DYD | --dyr DYR]   (starts the
#                                                                 simulator)
#            Add plots…                  report_plots.py          REPORT RUNS -o "REPORT - plots.docx"
# Notes:   The tools run in the worker process (run_worker.run_tool), so the simulator never loads in the GUI and the
#          output streams into the log like a test run. Each app passes its simulator name and model file kind (PSLF
#          DYD, PSS(R)E DYR); paths come from the app's own settings module.
#######################################################################################################################
import os
import tkinter as tk
from tkinter import filedialog, ttk

import settings


class ReportPanel(ttk.Frame):
    def __init__(self, master, on_tool, on_message, sim="PSLF", model=("dyd", "DYD", "PSLF dynamics"), standard=None):
        """on_tool(tool, args, label) starts a worker; on_message(text) writes to the log.
        model = (key, label, file-type name): ("dyd", "DYD", "PSLF dynamics") or ("dyr", "DYR", "PSS®E dynamics").
        standard: a standard's PDF, opened by a button named after the file (PSLF MOD tab: MOD-026-2); None = none."""
        super().__init__(master, padding=8)
        self.on_tool, self.on_message = on_tool, on_message
        self.model = model[0]
        files = (
            ("report", "Report", [("Word report", "*.docx")], "WORKING_DIR", "Existing report (.docx)"),
            (model[0], model[1], [(model[2], f"*.{model[0]}")], "MODELS_DIR",
             "Parameter tables (and models table in the SAV check)"),
            ("sav", "SAV", [(f"{sim} case", "*.sav")], "MODELS_DIR",
             f"Steady-state tables 4-1 / 4-2 (starts {sim}{', ~10 s' if sim == 'PSLF' else ''})"),
        )
        self.vars = {}
        for n, (key, label, types, folder, hint) in enumerate(files):
            ttk.Label(self, text=label).grid(row=2 * n, column=0, sticky="w", padx=(0, 8), pady=(4, 0))
            var = self.vars[key] = tk.StringVar()
            ttk.Entry(self, textvariable=var).grid(row=2 * n, column=1, sticky="ew", pady=(4, 0))
            ttk.Button(self, text="…", width=3, style="Small.TButton",
                       command=lambda k=key, t=types, f=folder: self._browse(k, t, f)).grid(row=2 * n, column=2,
                                                                                         padx=3, pady=(4, 0))
            ttk.Label(self, text=hint, style="Hint.TLabel").grid(row=2 * n + 1, column=1, sticky="w")
        self.columnconfigure(1, weight=1)

        bar = ttk.Frame(self)
        bar.grid(row=2 * len(files), column=0, columnspan=3, sticky="w", pady=(12, 0))
        self.buttons = [
            ttk.Button(bar, text="Check parameter tables", command=self._check_params),
            ttk.Button(bar, text="Update parameter tables…", command=self._update_params),
            ttk.Button(bar, text="Check steady-state tables", command=self._check_steady),
            ttk.Button(bar, text="Add plots…", command=self._add_plots),
        ]
        for b in self.buttons:
            b.pack(side="left", padx=(0, 6))
        ttk.Label(self, text="Checks change nothing. Update and Add plots write a new .docx; close the report in Word "
                             "first.",
                  style="Hint.TLabel").grid(row=2 * len(files) + 1, column=0, columnspan=3, sticky="w", pady=(6, 0))
        if standard:                    # a row of its own: beside the tools it would widen the app's left pane
            ttk.Button(self, text="📄 " + os.path.splitext(os.path.basename(standard))[0],
                       command=lambda: self._standard(standard)).grid(row=2 * len(files) + 2, column=0, columnspan=3,
                                                                      sticky="w", pady=(12, 0))

    def _standard(self, path):
        """The standard in the PC's PDF viewer."""
        if not os.path.isfile(path):
            self.on_message(f"Standard not found: {path}")
            return
        os.startfile(path)

    def set_busy(self, busy):
        for b in self.buttons:
            b.configure(state="disabled" if busy else "normal")

    # ------------------------------------------------------------------ inputs
    def _browse(self, key, types, folder):
        start = os.path.dirname(self.vars[key].get()) or getattr(settings, folder) or os.path.expanduser("~")
        reports = settings.WORKING_DIR and os.path.join(settings.WORKING_DIR, settings.REPORTS_FOLDER)
        if key == "report" and reports and os.path.isdir(reports):
            start = os.path.dirname(self.vars[key].get()) or reports
        path = filedialog.askopenfilename(parent=self, initialdir=start, filetypes=types)
        if path:
            self.vars[key].set(os.path.normpath(path))

    def _need(self, *keys):
        values = {k: self.vars[k].get().strip() for k in keys}
        missing = [k.upper() for k, v in values.items() if not v]
        bad = [v for v in values.values() if v and not os.path.isfile(v)]
        if missing or bad:
            self.on_message("Report: " + (f"choose the {' and '.join(missing)} file(s)" if missing
                                          else f"file not found: {bad[0]}"))
            return None
        return values

    # ------------------------------------------------------------------ actions
    def _check_params(self):
        v = self._need("report", self.model)
        if v:
            self.on_tool("report_tables", ["check", v["report"], v[self.model]], "Check parameter tables")

    def _update_params(self):
        v = self._need("report", self.model)
        if not v:
            return
        stem, ext = os.path.splitext(v["report"])
        out = filedialog.asksaveasfilename(parent=self, initialdir=os.path.dirname(stem),
                                           initialfile=os.path.basename(stem) + " - updated" + ext,
                                           defaultextension=".docx", filetypes=[("Word report", "*.docx")])
        if out:
            self.on_tool("report_tables", ["update", v["report"], v[self.model], "-o", os.path.normpath(out)],
                         "Update parameter tables")

    def _check_steady(self):
        v = self._need("report", "sav")
        if not v:
            return
        args = [v["report"], v["sav"]]
        model_file = self.vars[self.model].get().strip()
        if model_file:
            args += ["--" + self.model, model_file]
        self.on_tool("steady_state_check", args, "Check steady-state tables")

    def _add_plots(self):
        """Pick the folder of saved runs; each run's plot.png replaces the matching results figure (new .docx)."""
        v = self._need("report")
        if not v:
            return
        runs = filedialog.askdirectory(parent=self, title="Folder with the runs",
                                       initialdir=settings.CLIENTS_DIR or os.path.expanduser("~"))
        if runs:
            stem, ext = os.path.splitext(v["report"])
            self.on_tool("report_plots", [v["report"], os.path.normpath(runs), "-o", stem + " - plots" + ext],
                         "Add plots")
