#######################################################################################################################
# Title:   popout.py
# Author:  Jesse Harris
# Version: v1 (shared; from MOD_PSSE 04_GUI_V1 gui/popout.py)
# Purpose: Pop a panel out of the main window into a window of its own, and dock it back (engineer, 2026-12-03: the
#          Plots panel in both apps, the PSS(R)E MQT Tests list).
# Notes:   The panel is a tk.Frame host (Tk's "wm manage" takes tk frames, not ttk ones) holding the real panel, so the
#          panel and everything on it (its own Pop out button too) keep working as they are. detach() takes the host out
#          of its place in the main window, restore() puts it back; closing the window docks it. No simulator, no app
#          theme (the host's background is passed in).
#######################################################################################################################
import tkinter as tk
from tkinter import ttk

POP, DOCK = "⧉ Pop out", "⧉ Dock"


class PopOut:
    def __init__(self, host, title, detach, restore, on_change=None):
        """host: the tk.Frame to pop out; detach() / restore(): take it out of / put it back in the main window;
        on_change(out): after each move."""
        self.host, self.title, self.detach, self.restore = host, title, detach, restore
        self.on_change = on_change or (lambda out: None)
        self.out = False
        self.buttons = []

    def button(self, parent, **pack):
        """A Pop out / Dock button for this panel."""
        b = ttk.Button(parent, text=POP, style="Small.TButton", command=self.toggle)
        b.pack(**pack)
        self.buttons.append(b)
        return b

    def toggle(self):
        self.dock() if self.out else self.pop()

    def pop(self):
        if self.out:
            return
        h = self.host
        w, ht = max(h.winfo_width(), 400), max(h.winfo_height(), 300)
        x, y = h.winfo_rootx() + 40, h.winfo_rooty() + 40
        self.detach()
        h.tk.call("wm", "manage", h)
        h.tk.call("wm", "title", h, self.title)
        h.tk.call("wm", "geometry", h, f"{w}x{ht}+{x}+{y}")
        h.tk.call("wm", "protocol", h, "WM_DELETE_WINDOW", h.register(self.dock))
        self.out = True
        self._changed()

    def dock(self):
        if not self.out:
            return
        self.host.tk.call("wm", "forget", self.host)
        self.restore()
        self.out = False
        self._changed()

    def _changed(self):
        for b in self.buttons:
            if b.winfo_exists():
                b.configure(text=DOCK if self.out else POP)
        self.on_change(self.out)


def host(parent, bg):
    """The tk.Frame a pop-out panel lives in (bg: the app's background)."""
    return tk.Frame(parent, bg=bg, bd=0, highlightthickness=0)
