#######################################################################################################################
# Title:   plots.py
# Purpose: Put each run's plot.png into the matching figure of the results section of an EXISTING Word report
# Usage:   ..\.venv\Scripts\python report_plots.py REPORT.docx RUNS_DIR -o OUT.docx   (each app's thin wrapper)
# Notes:   - Shared by the PSLF and PSS(R)E apps (run folders have the same config.json / results.csv / meta.json).
#          - Plot entries = picture paragraphs followed by a "Figure ..." caption, inside the Heading 1 section whose
#            title has "Results". Their count must equal the number of runs (folders with config.json + plot.png);
#            otherwise nothing is written.
#          - Runs are matched to figures by caption, not by order:
#              "... voltage <step | change | set-point change> from A kV to B kV ..."
#                                                            -> mod026 run, POC V at the start / end of the run
#              "... frequency <step | step change | reference step> from 60 Hz to X Hz ... charging / discharging"
#                                                            -> mod027 run, its f_ref / f_step and the sign of its
#                                                               initial POC P
#              "... no-disturbance ..." / "flat run"         -> flat_run
#            Tiebreaks, never exclusions: "regulated bus" -> a Vreg / Freg run, "reference" / "set-point" -> Vref /
#            Fref; a caption naming only PV (or only BESS) prefers a run whose folder name doesn't name the other.
#          - The old picture is replaced (same width, height from the new plot's aspect ratio); its media file is
#            dropped once nothing refers to it.
#          - Writes a new file; refuses to write over the input or a file that is open in Word.
#######################################################################################################################
import argparse
import csv
import json
import os
import re
import struct
import sys
import zipfile

from lxml import etree

from mod_runner.report.tables import NS, W, locked, text

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
IMAGE_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"


# ------------------------------------------------------------------ report figures
def results_figures(body):
    """[(picture paragraph, caption text)] in the Heading 1 section whose title has 'Results'."""
    def heading1(p):
        s = p.find("w:pPr/w:pStyle", NS)
        return s is not None and s.get(W + "val").lower() == "heading1"

    els, figs, inside = list(body), [], None
    for i, el in enumerate(els):
        if el.tag != W + "p":
            continue
        if heading1(el):
            if inside:
                break
            inside = "result" in text(el).lower()
            continue
        if inside and el.findall(f".//{{{A}}}blip"):
            cap = next((e for e in els[i + 1:i + 3] if e.tag == W + "p" and text(e).strip()), None)
            if cap is not None and text(cap).strip().startswith("Figure"):
                figs.append((el, " ".join("".join(t.text or "" for t in cap.iter(W + "t")).split())))   # no field codes
    if inside is None:
        sys.exit("No Heading 1 section with 'Results' in its title found in the report.")
    return figs


def caption_kind(cap):
    """(kind, values) from a caption: ('voltage', (A, B) kV), ('frequency', (X Hz, 'charging'|'discharging'|None)),
    ('flat', None) or (None, None)."""
    c = cap.lower()
    if re.search(r"no[- ]disturbance|flat run", c):
        return "flat", None
    m = re.search(r"voltage[a-z\s-]*?from\s*([\d.]+)\s*kv\s*to\s*([\d.]+)\s*kv", c)
    if m:
        return "voltage", (float(m.group(1)), float(m.group(2)))
    m = re.search(r"frequency[a-z\s-]*?from\s*[\d.]+\s*hz\s*to\s*([\d.]+)\s*hz", c)
    if m:
        mode = "discharging" if "discharg" in c else "charging" if "charg" in c else None
        return "frequency", (float(m.group(1)), mode)
    return None, None


# ------------------------------------------------------------------ runs
def find_runs(folder):
    """Run folders (config.json + plot.png) in folder, or in its 'runs' subfolder."""
    def runs_in(d):
        return [os.path.join(d, n) for n in sorted(os.listdir(d))
                if os.path.isfile(os.path.join(d, n, "config.json")) and os.path.isfile(os.path.join(d, n, "plot.png"))]
    found = runs_in(folder)
    if not found and os.path.isdir(os.path.join(folder, "runs")):
        found = runs_in(os.path.join(folder, "runs"))
    return found


def run_info(run):
    """{name, dir, kind, test, v0, v1 (kV), f (Hz), p0 (MW)} from the run's config.json, meta.json and results.csv."""
    with open(os.path.join(run, "config.json")) as fh:
        cfg = json.load(fh)
    test, vals = cfg.get("test", ""), cfg.get("values", {})
    kind = ("flat" if test == "flat_run" else "voltage" if test.startswith("mod026")
            else "frequency" if test.startswith("mod027") else test)
    info = {"name": os.path.basename(run), "dir": run, "kind": kind, "test": test}
    v_base = 1.0
    try:
        with open(os.path.join(run, "meta.json")) as fh:
            v_base = float(json.load(fh).get("ppc", {}).get("v_base") or 1.0)
    except (OSError, ValueError):
        pass
    try:
        with open(os.path.join(run, "results.csv"), newline="") as fh:
            rows = [r for r in csv.DictReader(fh)]
        first = next(r for r in rows if r.get("poc_v") not in ("", "nan", None))
        last = next(r for r in reversed(rows) if r.get("poc_v") not in ("", "nan", None))
        info.update(v0=float(first["poc_v"]) * v_base, v1=float(last["poc_v"]) * v_base, p0=float(first["poc_p"]))
    except (OSError, StopIteration, KeyError, ValueError):
        pass
    f = vals.get("f_ref") if test.endswith("fref") else vals.get("f_step")
    if f is not None:
        info["f"] = float(f)
    return info


def score(kind, values, run):
    """Distance between a caption and a run (lower = better); None = can't be this run."""
    if run["kind"] != kind:
        return None
    if kind == "flat":
        return 0.0
    if kind == "voltage":
        if "v0" not in run:
            return None
        return abs(run["v0"] - values[0]) + abs(run["v1"] - values[1])
    if "f" not in run:
        return None
    s = abs(run["f"] - values[0]) * 100
    if values[1] and "p0" in run and (run["p0"] < 0) != (values[1] == "charging"):
        s += 1000                                      # charging = POC P below 0 at the start
    return s


def _named(text_, word):
    return re.search(rf"(?<![a-z]){word}(?![a-z])", text_.lower()) is not None


def hint_penalty(cap, run):
    """Tiebreaks from the caption's wording (never exclusions): Vreg / Freg vs Vref / Fref, PV vs BESS."""
    c, test, s = cap.lower(), run["test"].removeprefix("debug_"), 0.0
    want = "reg" if "regulated bus" in c else "ref" if re.search(r"reference|set-?point", c) else None
    if want and test.startswith(("mod026", "mod027")) and not test.endswith(want):
        s += 5
    for word, other in (("pv", "bess"), ("bess", "pv")):
        if _named(c, word) and not _named(c, other) and _named(run["name"], other) and not _named(run["name"], word):
            s += 500
    return s


def match(figs, runs):
    """{figure index: run index}, best captions first; exits with the reasons if any figure is left without a run."""
    pairs = []
    for i, (_, cap) in enumerate(figs):
        kind, values = caption_kind(cap)
        if kind is None:
            sys.exit(f"Can't tell which test this figure is for: '{cap}'")
        for j, run in enumerate(runs):
            s = score(kind, values, run)
            if s is not None:
                pairs.append((s + hint_penalty(cap, run), i, j))
    got, used = {}, set()
    for s, i, j in sorted(pairs):
        if i not in got and j not in used and s < 1000:
            got[i], used = j, used | {j}
    missing = [figs[i][1] for i in range(len(figs)) if i not in got]
    if missing:
        sys.exit("No run matches these figure(s):\n  " + "\n  ".join(missing)
                 + "\nRuns not used: " + ", ".join(runs[j]["name"] for j in range(len(runs)) if j not in used))
    return got


# ------------------------------------------------------------------ pictures
def png_size(data):
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG")
    return struct.unpack(">II", data[16:24])


def replace_picture(par, rid, size):
    """Point the paragraph's picture at rid; keep its width, set its height from size (w, h in pixels)."""
    blip = par.find(f".//{{{A}}}blip")
    old = blip.get(f"{{{R}}}embed")
    blip.set(f"{{{R}}}embed", rid)
    ext = par.find(f".//{{{WP}}}extent")
    cx = int(ext.get("cx"))
    cy = str(round(cx * size[1] / size[0]))
    ext.set("cy", cy)
    for e in par.findall(f".//{{{A}}}xfrm/{{{A}}}ext"):
        e.set("cy", cy)
    return old


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("report")
    ap.add_argument("runs", help="folder holding the run folders (or its parent, with a 'runs' subfolder)")
    ap.add_argument("-o", "--out", required=True, help="output .docx")
    a = ap.parse_args(argv)
    if os.path.abspath(a.out).lower() == os.path.abspath(a.report).lower():
        sys.exit("-o OUT.docx must be different from the input report")
    if locked(a.out):
        sys.exit(f"{a.out} is open in Word; close it first")

    src = zipfile.ZipFile(a.report)
    original = src.read("word/document.xml")
    root = etree.fromstring(original)
    figs = results_figures(root.find("w:body", NS))
    runs = [run_info(r) for r in find_runs(a.runs)]
    print(f"Report: {len(figs)} plot(s) in the results section")
    for _, cap in figs:
        print(f"  {cap}")
    print(f"Runs: {len(runs)} in {a.runs}")
    for r in runs:
        print(f"  {r['name']} ({r['test']})")
    if len(figs) != len(runs):
        sys.exit(f"The report has {len(figs)} plot(s) but there are {len(runs)} run(s). Nothing was written.")
    if not runs:
        sys.exit("No runs found (folders with config.json and plot.png). Nothing was written.")
    got = match(figs, runs)

    rels = etree.fromstring(src.read("word/_rels/document.xml.rels"))
    ids = {r.get("Id") for r in rels}
    names = set(src.namelist())
    new_parts, old_ids = {}, []
    print("\nPlots:")
    for i, (par, cap) in enumerate(figs):
        run = runs[got[i]]
        with open(os.path.join(run["dir"], "plot.png"), "rb") as fh:
            data = fh.read()
        n = 1
        while f"rIdPlot{n}" in ids or f"word/media/run_plot{n}.png" in names | set(new_parts):
            n += 1
        rid, part = f"rIdPlot{n}", f"word/media/run_plot{n}.png"
        ids.add(rid)
        new_parts[part] = data
        etree.SubElement(rels, f"{{{PKG}}}Relationship", Id=rid, Type=IMAGE_REL, Target=part[len("word/"):])
        old_ids.append(replace_picture(par, rid, png_size(data)))
        print(f"  {cap}\n    <- {run['name']}")

    # drop the old pictures' relationships and media once nothing refers to them
    doc = etree.tostring(root, encoding="UTF-8")
    drop = set()
    for rid in set(old_ids):
        if f'"{rid}"'.encode() in doc:
            continue
        rel = next((r for r in rels if r.get("Id") == rid), None)
        if rel is not None:
            rels.remove(rel)
            drop.add("word/" + rel.get("Target").lstrip("/").removeprefix("word/"))
    still = b"".join(src.read(n) for n in names if n.endswith(".rels") and n != "word/_rels/document.xml.rels")
    still += etree.tostring(rels)
    drop = {p for p in drop if p[len("word/"):].encode() not in still}

    types = etree.fromstring(src.read("[Content_Types].xml"))
    if not any(d.get("Extension", "").lower() == "png" for d in types.findall(f"{{{CT}}}Default")):
        etree.SubElement(types, f"{{{CT}}}Default", Extension="png", ContentType="image/png")

    end = original.index(b"?>") + 2                                # keep Word's own XML declaration bytes
    sep = b"\r\n" if original[end:end + 2] == b"\r\n" else b""
    changed = {"word/document.xml": original[:end] + sep + doc,
               "word/_rels/document.xml.rels": etree.tostring(rels, xml_declaration=True, encoding="UTF-8",
                                                              standalone=True),
               "[Content_Types].xml": etree.tostring(types, xml_declaration=True, encoding="UTF-8", standalone=True)}
    with zipfile.ZipFile(a.out, "w", zipfile.ZIP_DEFLATED) as out:
        for info in src.infolist():
            if info.filename in drop:
                continue
            zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = info.external_attr
            out.writestr(zi, changed.get(info.filename) or src.read(info.filename))
        for part, data in new_parts.items():
            out.writestr(part, data)
    print(f"\nWrote {a.out} ({len(figs)} plot(s) replaced, {len(drop)} old picture(s) removed)")

