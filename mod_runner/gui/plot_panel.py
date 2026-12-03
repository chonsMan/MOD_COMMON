#######################################################################################################################
# Title:   plot_panel.py
# Author:  Jesse Harris
# Version: v1 (shared; from MOD_PSLF 04_GUI_V3 plot_panel.py v3)
# Purpose: Embedded matplotlib canvas (FigureCanvasTkAgg) with mouse cursor / zoom (gui/plot_interact.py); legends
#          shown or hidden by the app's Legend tick (set_legends, 2026-12-03; the figure itself, so plot.png, untouched)
#######################################################################################################################
import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from gui import theme
from gui.plot_interact import PlotInteractor


class PlotPanel(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.box = theme.boxed(self)
        self.box.pack(fill="both", expand=True)
        self.canvas = None
        self.interactor = None
        self.legends = True         # the app's Legend tick (engineer, 2026-12-03): every figure shown, screen only
        self.placeholder = tk.Label(self.box, text="📈\n\nRun a test, or pick a run and press Show / Units / Channels.",
                                    bg=theme.PANEL, fg=theme.MUTED, font=("Segoe UI", 12), justify="center")
        self.placeholder.pack(fill="both", expand=True)

    def show(self, fig):
        self.clear()
        self.placeholder.pack_forget()
        self.canvas = FigureCanvasTkAgg(fig, master=self.box)
        self.interactor = PlotInteractor(self.canvas, fig)
        self.canvas.get_tk_widget().pack(side="top", fill="both", expand=True)
        self._apply_legends()
        self.canvas.draw()

    def set_legends(self, on):
        """Show or hide the legends of the figure shown and of every one shown after it (plot.png keeps its own)."""
        self.legends = bool(on)
        if self.canvas is not None:
            self._apply_legends()
            self.canvas.draw_idle()

    def _apply_legends(self):
        fig = self.canvas.figure
        for leg in [ax.get_legend() for ax in fig.axes] + list(fig.legends):
            if leg is not None:
                leg.set_visible(self.legends)

    def clear(self):
        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
            self.canvas = None
            self.interactor = None
        self.placeholder.pack(fill="both", expand=True)
