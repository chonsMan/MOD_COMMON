#######################################################################################################################
# Title:   report.py
# Author:  Jesse Harris
# Version: v3 (shared; from MOD_PSSE 04_GUI_V1 engine/prc/report.py)
# Purpose: PRC-029-1 Evidence Summary: put a PRC run's figures into the engineer's draft Word report, one above each
#          "Simulation Results" figure caption (Figure 8-1 ... 8-16).
# Notes:   Plan: MOD_PSSE\06_MARKDOWN\PRC029_Tests_Plan.md section 9. Simulator-free and tkinter-free; python-docx is
#          imported in fill() only, so the app runs without it until a report is made. Uses the app's engine.prc.plots
#          and engine.prc.suite (each app has its own), as calculator.py uses the app's settings.
#          The draft is never changed: the filled copy is "<draft> - filled.docx" beside it (re-filling the filled copy
#          writes over it). Figures and report.json (what went where) go to <run>\report\.
#          Captions are matched as the IBR tool's docx_plots does: test (HVRT/LVRT/HFRT/LFRT), quantity (Voltage,
#          Reactive Power, Real Power, Frequency) and, for HVRT/LVRT, Leading/Lagging, read from the caption text under
#          the Heading 1 "Simulation Results" (found by text, not number). Only paragraphs starting "Figure" count, so
#          the intro prose (also Caption style) is skipped. A picture already above a caption is replaced, not stacked.
#          Figures look like the delivered reports': one quantity, titled ("Voltage for HVRT Test (Lag)"), POC only,
#          6.5 in wide, log time for a full-length HVRT. Everything else in the report (relay tables, Figures 4-x / 6-x,
#          Pass/Fail) stays the engineer's.
#######################################################################################################################
import json
import os
from datetime import datetime

import pandas as pd
from matplotlib.figure import Figure

from engine.prc.plots import LOG_X_LEFT, ROWS, full_length_hvrt
from engine.prc.suite import STEPS
from mod_runner.plotting.plots import COLORS, _a, _pad_ylim

QUANTITY = {"V": ("Voltage", "Voltage [pu]"), "Q": ("Reactive Power", "Reactive Power [MVAr]"),
            "P": ("Real Power", "Real Power [MW]"), "F": ("Frequency", "Frequency [Hz]")}
SIZE_IN, DPI, WIDTH_IN = (9.75, 5.4), 150, 6.5      # 6.5 x 3.6 in in Word, as the delivered reports
HEADING = "simulation results"
FILLED = " - filled"


# ---------------------------------------------------------------------------------------------- captions
def caption_key(text):
    """(test, quantity, condition) from a caption, e.g. "Figure 8-2: POC Reactive Power for HVRT Test (Lagging)" ->
    ("HVRT", "Q", "lag"). Condition is None for HFRT/LFRT (run once, on the base case). None if not a PRC figure."""
    s = text.lower()
    test = next((t for t in ("hvrt", "lvrt", "hfrt", "lfrt") if t in s), None)
    q = ("Q" if "reactive power" in s else "P" if "real power" in s or "active power" in s else
         "V" if "voltage" in s else "F" if "frequency" in s else None)
    if not test or not q:
        return None
    if test in ("hfrt", "lfrt"):
        return test.upper(), q, None
    cond = "lead" if "lead" in s else "lag" if "lag" in s else None
    return (test.upper(), q, cond) if cond else None          # HVRT/LVRT ran on both: the caption must say which


def _text(p):
    """All text of a paragraph, fields included (caption numbers are SEQ fields; "8-1" is often a no-break hyphen)."""
    from docx.oxml.ns import qn
    t, hyphen = qn("w:t"), qn("w:noBreakHyphen")
    return "".join("-" if n.tag == hyphen else n.text or "" for n in p._p.iter(t, hyphen))


def find_captions(doc):
    """[(paragraph, caption text, key)] for every figure caption under the "Simulation Results" heading."""
    out, inside = [], False
    for p in doc.paragraphs:
        style = p.style.name if p.style is not None else ""
        if style.startswith("Heading 1"):
            inside = _text(p).strip().lower().startswith(HEADING)
            continue
        text = _text(p).strip()
        if inside and style == "Caption" and text.lower().startswith("figure"):
            out.append((p, text, caption_key(text)))
    return out


# ---------------------------------------------------------------------------------------------- figures
def step_folder(test, cond):
    return next(f for f, kind, t, c in STEPS if kind == "test" and t == test and c == cond)


def report_figure(df, test, cond, q):
    """One quantity at the POC, titled as in the delivered reports."""
    name, ylabel = QUANTITY[q]
    col, _, _, span = ROWS[q]
    t, y = _a(df["time"]), _a(df[col])
    log_x = full_length_hvrt(test, float(t.max()))
    fig = Figure(figsize=SIZE_IN, tight_layout=True)
    ax = fig.add_subplot(1, 1, 1)
    ax.plot(t, y, linewidth=2.0, color=COLORS[0], label=f"POC {name}")
    title = f"{name} for {test} Test" + (f" ({cond.title()})" if cond else "")
    ax.set_title(title, fontsize=14, fontweight="bold")
    ax.set_xlabel("Time [s]", fontsize=12)
    ax.set_ylabel(ylabel, fontsize=12)
    if log_x:
        ax.set_xscale("log")
    ax.grid(True, which="both", linestyle="--", color="lightgrey", linewidth=0.6)
    ax.set_xlim(LOG_X_LEFT if log_x else 0, float(t.max()))
    ax.ticklabel_format(axis="y", useOffset=False)
    _pad_ylim(ax, y, span)
    ax.legend(loc="upper left", fontsize=11)
    return fig, title


def make_figures(run_dir, keys):
    """PNG per (test, q, cond) in keys that the run has, in <run>\\report\\. Returns ({key: (png, title, step)},
    [notes])."""
    out_dir = os.path.join(run_dir, "report")
    os.makedirs(out_dir, exist_ok=True)
    made, notes, frames = {}, [], {}
    for test, q, cond in keys:
        folder = step_folder(test, cond)
        if folder not in frames:
            step = os.path.join(run_dir, folder)
            csv, meta = os.path.join(step, "results.csv"), os.path.join(step, "meta.json")
            frames[folder] = pd.read_csv(csv) if os.path.isfile(csv) else None
            if frames[folder] is None:
                notes.append(f"{folder}: no results (not run, skipped or failed)")
            else:
                with open(meta) as fh:
                    trip = json.load(fh).get("prc_trip")
                if trip:
                    notes.append(f"{folder}: {trip.get('source', '')} trip at {trip['t']:g} s "
                                 f"({', '.join(trip['units'])})")
                if test == "HVRT" and not full_length_hvrt(test, float(frames[folder]["time"].max())):
                    notes.append(f"{folder}: HVRT ran {frames[folder]['time'].max():.0f} s only, not the full "
                                 f"profile (raise the HVRT t_stop)")
        df = frames[folder]
        if df is None:
            continue
        fig, title = report_figure(df, test, cond, q)
        png = os.path.join(out_dir, f"{test}{'_' + cond.upper() if cond else ''}_{q}.png")
        fig.savefig(png, dpi=DPI)
        made[(test, q, cond)] = (png, title, folder)
    return made, notes


# ---------------------------------------------------------------------------------------------- the report
def output_path(draft):
    stem, ext = os.path.splitext(draft)
    return draft if stem.endswith(FILLED) else stem + FILLED + ext


def fill(run_dir, draft):
    """Fill the draft's Simulation Results figures from run_dir. Returns the report record (also saved as
    <run>\\report\\report.json): output path, placed figures, captions left empty, notes."""
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml.ns import qn
    from docx.shared import Inches
    from docx.text.paragraph import Paragraph

    doc = Document(draft)
    captions = find_captions(doc)
    if not captions:
        raise ValueError(f"No figure captions under a \"Simulation Results\" heading in {os.path.basename(draft)}.")
    keys = sorted({k for _, _, k in captions if k}, key=lambda k: (step_folder(k[0], k[2]), k[1]))
    made, notes = make_figures(run_dir, keys)

    placed, empty = [], []
    for p, text, key in captions:
        if key not in made:
            empty.append(text + ("" if key else "  (not a PRC test figure)"))
            continue
        png, title, folder = made[key]
        prev = p._p.getprevious()
        holder = None
        if prev is not None and prev.tag == qn("w:p") and next(prev.iter(qn("w:drawing")), None) is not None:
            holder = Paragraph(prev, p._parent)                     # a figure already there: replace it
            for r in holder._p.findall(qn("w:r")):
                holder._p.remove(r)
        holder = holder or p.insert_paragraph_before("")
        holder.alignment = WD_ALIGN_PARAGRAPH.CENTER
        holder.add_run().add_picture(png, width=Inches(WIDTH_IN))
        placed.append({"caption": text, "figure": os.path.basename(png), "title": title, "step": folder})

    out = output_path(draft)
    doc.save(out)
    record = {"made": datetime.now().isoformat(timespec="seconds"), "draft": draft, "output": out,
              "run": run_dir, "placed": placed, "empty": empty, "notes": notes}
    with open(os.path.join(run_dir, "report", "report.json"), "w") as fh:
        json.dump(record, fh, indent=2)
    return record
