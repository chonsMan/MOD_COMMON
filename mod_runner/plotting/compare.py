#######################################################################################################################
# Title:   compare.py
# Author:  Jesse Harris
# Version: v1 (shared)
# Purpose: Compare (Pin as reference): draw a pinned reference run over a figure already built.
# Notes:   Plan: MOD_PSLF 06_MARKDOWN\completed\Plot_Compare_Plan.md (idea: the IBR Test Tool's Pin as Reference).
#          The figure builders tag each model line with gid = its results.csv column ("poc_q", "g1001_1_q") or
#          "raw:<column>" for a raw channel; measured play-in, PSCAD / TSAT and markers carry no gid and get no twin.
#          The twin is the reference's same column: the line's colour and width, dotted, alpha 0.8, "<label> (ref)".
#          Each run keeps its own time vector (no shift). x limits are kept; y limits widen to fit the reference.
#          Screen only: never used for plot.png or report figures. No tk, no simulator.
#######################################################################################################################
import os

import numpy as np

REF_STYLE = ":"
REF_ALPHA = 0.8
RAW = "raw:"


def pin_target(shown_dir):
    """The folder to pin for the run shown: a suite step pins its whole suite (the folder above it holds a config.json),
    so every step is compared with the same step of the reference."""
    parent = os.path.dirname(os.path.normpath(shown_dir))
    return parent if os.path.isfile(os.path.join(parent, "config.json")) else os.path.normpath(shown_dir)


def is_run_folder(path):
    """A folder that can be pinned: it has a results.csv, or a step subfolder that has one."""
    if os.path.isfile(os.path.join(path, "results.csv")):
        return True
    try:
        return any(os.path.isfile(os.path.join(path, n, "results.csv")) for n in os.listdir(path))
    except OSError:
        return False


def reference_dir(ref, shown_dir):
    """(folder whose results.csv is the reference for shown_dir, "") or (None, why not)."""
    if not os.path.isdir(ref):
        return None, f"the reference {ref} no longer exists"
    if os.path.isfile(os.path.join(ref, "results.csv")):
        return ref, ""
    step = os.path.basename(os.path.normpath(shown_dir))
    if os.path.isfile(os.path.join(ref, step, "results.csv")):
        return os.path.join(ref, step), ""
    return None, f"{os.path.basename(ref)} has no step {step} with results"


def _a(values):
    return np.asarray(values, dtype=float)


def add_reference(fig, ref_df, raw_df=None):
    """Draw ref_df's column (raw_df(): the raw channel table, called only when a raw line is shown) under every tagged
    line of fig. Returns the gids the reference doesn't have."""
    missing, raw = [], None
    for ax in fig.axes:
        lines = [l for l in ax.get_lines() if l.get_gid()]
        if not lines:
            continue
        xlim = ax.get_xlim()
        leg = ax.get_legend()
        added = []
        for line in lines:
            gid = line.get_gid()
            if gid.startswith(RAW):
                if raw is None and raw_df is not None:
                    raw = raw_df()
                src, col = raw, gid[len(RAW):]
            else:
                src, col = ref_df, gid
            if src is None or col not in src or "time" not in src or src[col].isna().all():
                missing.append(gid)
                continue
            label = line.get_label()
            twin, = ax.plot(_a(src["time"]), _a(src[col]), color=line.get_color(), linewidth=line.get_linewidth(),
                            linestyle=REF_STYLE, alpha=REF_ALPHA,
                            label=("_" if label.startswith("_") else "") + f"{label.lstrip('_')} (ref)")
            added.append((line, twin))
        if not added:
            continue
        ax.set_xlim(xlim)
        _widen_y(ax, [t for _, t in added], xlim)
        if leg is not None:
            _extend_legend(ax, leg, added)
    return missing


def _widen_y(ax, twins, xlim):
    """Widen the y axis (never narrow it) so the reference traces inside the time window fit."""
    lo, hi = ax.get_ylim()
    x0, x1 = min(xlim), max(xlim)
    ys = []
    for t in twins:
        x, y = _a(t.get_xdata()), _a(t.get_ydata())
        ys.append(y[(x >= x0) & (x <= x1)])
    y = np.concatenate(ys) if ys else np.empty(0)
    y = y[np.isfinite(y)]
    if not len(y):
        return
    new_lo, new_hi = min(lo, float(y.min())), max(hi, float(y.max()))
    if (new_lo, new_hi) != (lo, hi):
        pad = 0.05 * (new_hi - new_lo)
        ax.set_ylim(new_lo - (pad if new_lo < lo else 0), new_hi + (pad if new_hi > hi else 0))


def _extend_legend(ax, leg, added):
    """The legend as it was plus a "(ref)" entry after each line it lists (custom handles kept)."""
    labels = [t.get_text() for t in leg.get_texts()]
    drawn = dict(zip(*reversed(ax.get_legend_handles_labels())))      # the axis's own artists, by label
    handles = [drawn.get(name, h) for name, h in zip(labels, leg.legend_handles)]   # else the legend's (custom)
    for line, twin in added:
        name = line.get_label()
        if name in labels and not twin.get_label().startswith("_"):
            i = labels.index(name) + 1
            handles.insert(i, twin)
            labels.insert(i, twin.get_label())
    size = leg.get_texts()[0].get_fontsize() if leg.get_texts() else None
    inside = tuple(leg.get_bbox_to_anchor().bounds) == tuple(ax.bbox.bounds)
    kw = {"loc": leg._loc} if inside else {"loc": "upper left", "bbox_to_anchor": (1.01, 1.0)}
    ax.legend(handles, labels, prop={"size": size} if size else None, **kw)
