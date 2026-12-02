#######################################################################################################################
# Title:   overlays.py
# Author:  Jesse Harris
# Version: v1 (shared)
# Purpose: PSCAD (.psout) and TSAT (.csv) results drawn over an MQT step (PSS(R)E MQT v2 plan section 6): read a file's
#          V / P / Q / f signals with the location each measures (POC, POI or the units), and keep which file belongs
#          to which test (overlays.json, assigned by hand).
# Notes:   No psspy, no tk (the PSLF app can use it). Ideas from the IBR Test Tool's PscadOverlay.py / TsatOverlay.py.
#          PSCAD: the Main page's Output Channel blocks (mhi.psout), a name read once (Robin wires F_HV twice). TSAT:
#          the header is the first row starting "Time"; the metadata block above it is kept (its sign-convention line is
#          shown in the Overlays window). Every channel is kept (channel names, for the choice); a signal is a channel
#          whose name gives its quantity (PSCAD: the first letter P / Q / V / F; TSAT: the words) and whose name has no
#          cmd / ref / grid (set-points, not measurements). Location from the name: poc -> POC, poi -> POI, inv -> the
#          units; none (F_HV) -> the POC. A location's quantity not found by name is picked by the engineer
#          (channels {"poc_v": name, ...}, "" = none); nothing is guessed.
#          Unit check: V mid-point outside 0.5-1.5 p.u., or f neither near the base frequency nor near 1 p.u. (a
#          mid-point under 10 is p.u., scaled to Hz as the IBR tool; near = within F_NEAR), is said; the file is still
#          drawn.
#          Read once per file version (path, size, mtime) for the session. thin() keeps a trace's min / max per bucket
#          for drawing (1 ms PSCAD data: 100,000 points), in memory only.
#          overlays.json (in the play-in's MQT folder): {"<region>/<test id>": {"pscad": {...}, "tsat": {...}}}, each
#          {"file" (relative to its folder, PSCAD or TSAT beside overlays.json), "size", "mtime" (when assigned),
#          "start" (s of file time; not drawn before), "offset" (s added to the file's time), "channels"}.
#######################################################################################################################
import csv
import json
import os
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

SOURCES = ("pscad", "tsat")
FOLDERS = {"pscad": "PSCAD", "tsat": "TSAT"}            # beside overlays.json
EXTENSIONS = {"pscad": ".psout", "tsat": ".csv"}
NAMES = {"pscad": "PSCAD", "tsat": "TSAT"}
DEFAULT_START = {"pscad": 5.0, "tsat": 0.0}            # Robin's PSCAD runs start from zero, settled by about 5 s
QUANTITIES = ("v", "p", "q", "f")
LOCATIONS = ("poc", "poi", "units")
CHOOSABLE = ("poc", "poi")                             # locations whose channels the engineer may pick
SKIP = ("cmd", "ref", "grid")
TSAT_WORDS = (("reactive power", "q"), ("active power", "p"), ("real power", "p"), ("voltage", "v"),
              ("frequency", "f"))                      # "reactive" holds "active": tested first
V_RANGE = (0.5, 1.5)
F_NEAR = 0.35        # f within 35 % of the base (Hz) or of 1 (p.u.): Robin's protection tests sit at 50 / 70 Hz
PSOUT_MISSING = ("PSCAD files can't be read: the mhi.psout package isn't installed in the app's Python "
                 "(pip install mhi-psout).")


class OverlayError(Exception):
    """A file that can't be read (the message says why)."""


class MissingPsout(OverlayError):
    """mhi.psout isn't installed: said once by the caller."""


@dataclass
class Overlay:
    path: str
    source: str
    channels: dict                                     # name -> (time, values), every channel, file order
    meta: list = field(default_factory=list)           # TSAT: the lines above the header
    sign: str = ""                                     # TSAT: its sign-convention line

    def names(self):
        return list(self.channels)


# ------------------------------------------------ Reading ------------------------------------------------------------#
def read_pscad(path):
    """Every Output Channel on the PSCAD file's Main page (run 0)."""
    try:
        import mhi.psout
    except ImportError:
        raise MissingPsout(PSOUT_MISSING) from None
    channels = {}
    with mhi.psout.File(path) as fh:
        run = fh.run(0)
        main = next(iter(next(iter(fh.root.calls())).calls()))      # Root -> Main
        for comp in main.calls():
            if comp["Description"] != "Output Channel" or comp["Name"] in channels:
                continue
            leaf = next((leaf for rec in comp.calls() for leaf in rec.calls()), None)
            if leaf is None:
                continue
            trace = run.trace(leaf)
            channels[comp["Name"]] = (np.asarray(trace.domain.data, float), np.asarray(trace.data, float))
    if not channels:
        raise OverlayError(f"{os.path.basename(path)}: no Output Channel on the Main page.")
    return Overlay(path, "pscad", channels)


def read_tsat(path):
    """A TSAT result CSV: the header is the first row whose first cell starts with "Time"."""
    meta, header = [], None
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as fh:
        for n, row in enumerate(csv.reader(fh)):
            if row and row[0].strip().lower().startswith("time"):
                header = n
                break
            cells = [c.strip() for c in row if c.strip()]
            if cells:
                meta.append(cells[0] + (": " + ", ".join(cells[1:]) if cells[1:] else ""))
    if header is None:
        raise OverlayError(f"{os.path.basename(path)}: no header row starting with 'Time'.")
    df = pd.read_csv(path, skiprows=header, encoding="utf-8-sig", encoding_errors="replace")
    df = df.apply(pd.to_numeric, errors="coerce")
    t = df.iloc[:, 0].to_numpy(float)
    channels = {str(c).strip(): (t, df[c].to_numpy(float)) for c in df.columns[1:]}
    if not channels:
        raise OverlayError(f"{os.path.basename(path)}: no signal columns after Time.")
    sign = next((m for m in meta if "sign convention" in m.lower()), "")
    return Overlay(path, "tsat", channels, meta, sign)


_CACHE = {}


def read(source, path):
    """read_pscad / read_tsat, once per file version for the session. Raises OverlayError (MissingPsout)."""
    try:
        st = os.stat(path)
    except OSError:
        raise OverlayError(f"{os.path.basename(path)} isn't there (moved or deleted?).") from None
    key = (os.path.normcase(os.path.abspath(path)), st.st_size, st.st_mtime_ns)
    if key not in _CACHE:
        try:
            _CACHE[key] = (read_pscad if source == "pscad" else read_tsat)(path)
        except OverlayError:
            raise
        except Exception as e:      # a damaged or unexpected file: one line saying so, never a crash
            raise OverlayError(f"{os.path.basename(path)}: {type(e).__name__}: {e}") from None
    return _CACHE[key]


# ------------------------------------------------ Signals ------------------------------------------------------------#
def quantity(source, name):
    """"v" / "p" / "q" / "f" from a channel's name, or None (not a signal, or a set-point)."""
    low = name.lower()
    if not name or any(k in low for k in SKIP):
        return None
    if source == "pscad":
        return name[0].lower() if name[0].lower() in QUANTITIES else None
    return next((q for word, q in TSAT_WORDS if word in low), None)


def location(name):
    """"poc", "poi" or "units" from a channel's name; one with none of them (F_HV) goes with the POC. TSAT: the words
    before "|" only (after it come the bus names, e.g. "POC Voltage (pu) | Bus 2 [J3992_POI 345 kV]")."""
    low = name.split("|")[0].lower()
    return "poc" if "poc" in low else "poi" if "poi" in low else "units" if "inv" in low else "poc"


def by_name(ov):
    """{"<loc>_<q>": channel name} found by name (the first channel of each)."""
    out = {}
    for name in ov.channels:
        q = quantity(ov.source, name)
        if q is not None:
            out.setdefault(f"{location(name)}_{q}", name)
    return out


def chosen(ov, channels=None):
    """{"<loc>_<q>": channel name}: by name, with the engineer's choice laid over ("" = none). A chosen channel no
    longer in the file is dropped."""
    out = by_name(ov)
    for k, name in (channels or {}).items():
        if not name:
            out.pop(k, None)
        elif name in ov.channels:
            out[k] = name
    return out


def _mid(y):
    y = y[np.isfinite(y)]
    return float(y[len(y) // 2]) if len(y) else float("nan")


def signals(ov, channels=None, f_base=60.0):
    """{"<loc>_<q>": (time, values)}: f in Hz (a p.u. channel, mid-point < 10, scaled by f_base)."""
    out = {}
    for k, name in chosen(ov, channels).items():
        t, y = ov.channels[name]
        if k.endswith("_f") and abs(_mid(y)) < 10:
            y = y * f_base
        out[k] = (t, y)
    return out


def check(ov, channels=None, f_base=60.0):
    """Short notes on what looks wrong: a V or f whose mid-point isn't p.u. / Hz, the POC's V / P / Q / f not found."""
    notes = []
    picked = chosen(ov, channels)
    for k, name in picked.items():
        m = _mid(ov.channels[name][1])
        if k.endswith("_v") and not V_RANGE[0] <= m <= V_RANGE[1]:
            notes.append(f"{name} doesn't look like p.u. voltage (mid-point {m:.4g})")
        if k.endswith("_f") and not (abs(m - f_base) <= F_NEAR * f_base or abs(m - 1.0) <= F_NEAR):
            notes.append(f"{name} doesn't look like frequency (mid-point {m:.4g})")
    missing = [q.upper() for q in QUANTITIES if f"poc_{q}" not in picked]
    if missing:
        notes.append("no POC " + " / ".join(missing) + " by name: choose channels…")
    return notes


def thin(t, y, buckets=1500):
    """(t, y) cut to at most 2 x buckets points for drawing: each bucket's min and max, in time order, so spikes
    stay."""
    n = len(t)
    if n <= 2 * buckets:
        return t, y
    k = n // buckets
    m = k * buckets
    rows = np.where(np.isfinite(y[:m]), y[:m], np.nan).reshape(buckets, k)
    filled = np.nan_to_num(rows, nan=np.nanmean(y) if np.isfinite(y).any() else 0.0)
    lo, hi = filled.argmin(axis=1), filled.argmax(axis=1)
    base = np.arange(buckets) * k
    idx = np.concatenate([np.column_stack([base + np.minimum(lo, hi), base + np.maximum(lo, hi)]).ravel(),
                          np.arange(m, n)])
    return t[idx], y[idx]


# ------------------------------------------------ Assignments (overlays.json) ----------------------------------------#
def folder(json_path, source):
    """The source's folder: PSCAD or TSAT beside overlays.json."""
    return os.path.join(os.path.dirname(json_path), FOLDERS[source])


def files(json_path, source):
    """The file names in the source's folder, sorted."""
    d = folder(json_path, source)
    try:
        return sorted((f for f in os.listdir(d) if f.lower().endswith(EXTENSIONS[source])), key=str.lower)
    except OSError:
        return []


def load(json_path):
    """{"<region>/<test id>": {"pscad": {...}, "tsat": {...}}}; {} when there is none (or it can't be read)."""
    try:
        with open(json_path, encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def save(json_path, data):
    os.makedirs(os.path.dirname(json_path), exist_ok=True)
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump({k: v for k, v in sorted(data.items()) if v}, fh, indent=2)


def entry(json_path, source, name, start, offset, channels=None):
    """An assignment: the file (relative to its folder) with its size and date now."""
    st = os.stat(os.path.join(folder(json_path, source), name))
    return {"file": name, "size": st.st_size, "mtime": st.st_mtime, "start": start, "offset": offset,
            "channels": dict(channels or {})}


def state(json_path, source, e):
    """"gone", "changed" (size or date since assigned) or "" (as assigned)."""
    try:
        st = os.stat(os.path.join(folder(json_path, source), e["file"]))
    except OSError:
        return "gone"
    return "changed" if st.st_size != e.get("size") or abs(st.st_mtime - (e.get("mtime") or 0)) > 1.0 else ""
