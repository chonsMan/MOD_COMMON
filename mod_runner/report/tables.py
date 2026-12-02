#######################################################################################################################
# Title:   tables.py
# Purpose: Check / refresh model parameter tables in an EXISTING Word report from a model file (PSLF DYD or PSS(R)E
#          DYR). Shared by both apps; each app's 07_REPORT_TABLES\report_tables.py passes its own model-file reader
#          and catalogue folder to main().
# Notes:   - read_models(path) -> [(model, bus, id, {key_lower: value_str}), ...] in file order.
#          - Catalogue (catalogue/<model>.json) = labels, descriptions, number format, per-unit display. Source of truth
#            for names; values always come from the model file. "also": other model names using the same catalogue
#            (PSS(R)E user-model forms, e.g. REGCAU1); a param's "alt_labels": other row labels accepted as that
#            parameter and left as they are (e.g. "PfFlag" for PFflag).
#          - Tables are found by caption ("<MODEL> ... Parameters" or "Parameters ... <model>", any case, not
#            "Limits"), never by position.
#          - Value columns are the cells after Label / Description. Columns headed Provided / OEM / Manufacturer are
#            never touched. One value column: every record's value in it (stacked "value (n)" when they differ). One
#            column per record (e.g. "PV | BESS"): column i = record i in file order. Otherwise the table is skipped.
#          - update is surgical: rewrites only value cells whose text changes, fixes labels that differ from the
#            catalogue, inserts rows for parameters missing from a table. Never deletes rows (reports them instead).
#          - Writes a new file; refuses to write over the input or a file that is open in Word.
#          Design notes: MOD_PSLF\06_MARKDOWN\completed\Report_Table_Generator.md, MOD_PSSE\06_MARKDOWN\Report_Tab_Plan.md
#######################################################################################################################
import argparse
import copy
import glob
import json
import os
import re
import sys
import zipfile

from lxml import etree

NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
W = "{%s}" % NS["w"]
W14 = "{http://schemas.microsoft.com/office/word/2010/wordml}"
NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
NOT_VALIDATED = re.compile(r"provid|\boem\b|manufactur", re.I)   # value columns that aren't the model being checked


# ------------------------------------------------------------------ catalogue / expected values
def load_catalogue(folder):
    cats = {}
    for f in glob.glob(os.path.join(folder, "*.json")):
        with open(f, encoding="utf-8") as fh:
            c = json.load(fh)
        for m in [c["model"]] + c.get("also", []):
            cats[m] = c
    return cats


def fmt(value, min_dec):
    """Model-file value as shown in the report: at least min_dec decimals, never fewer than the file wrote."""
    v = float(value)
    if "e" in value.lower():                              # 0.20000E-01 (DYR): the decimals the number needs
        value = repr(v)
    dyd_dec = len(value.split(".")[1]) if "." in value else 0
    if min_dec == 0 and v == int(v):
        return str(int(v))
    return f"{v:.{max(min_dec, dyd_dec)}f}"


def expected_rows(cat, units, warn, src="DYD"):
    """{label: (param, [line, ...])}; a line is (text, unit_number or None for a single shared value).

    Keyed by label, not key: repc_d has both a plant 'pmax' (Pmax) and per-device 'pmax#' (Pmax#).
    """
    out = {}
    for p in cat["params"]:
        names = [p["key"]] + cat.get("aliases", {}).get(p["key"], [])
        if p["indexed"]:                                  # busn1, busn2, ... in one record (repc_d)
            rec, n, vals = units[0], 1, []
            while any(f"{k}{n}" in rec for k in names):
                vals.append(next(rec[f"{k}{n}"] for k in names if f"{k}{n}" in rec))
                n += 1
            lines = [(fmt(v, p["min_dec"]), i + 1) for i, v in enumerate(vals)]
        else:
            vals = [next((u[k] for k in names if k in u), None) for u in units]
            if any(v is None for v in vals):
                if all(v is None for v in vals):
                    continue                              # not in this model file: no row expected
                warn(f"{cat['model']}: '{p['key']}' missing for some units")
            shown = [fmt(v, p["min_dec"]) if v is not None else "N/A" for v in vals]
            if p["per_unit"] or len(set(shown)) > 1:
                lines = [(s, i + 1) for i, s in enumerate(shown)]
            else:
                lines = [(shown[0], None)]
        if lines:
            out[p["label"]] = (p, lines)
    known = {k for p in cat["params"] for k in [p["key"]] + cat.get("aliases", {}).get(p["key"], [])}
    unknown = []
    for u in units:
        for k in u:
            base = re.sub(r"\d+$", "", k)
            if k not in known and base not in known and k not in cat.get("skip", []) and k not in unknown:
                unknown.append(k)
    for k in unknown:
        warn(f"{cat['model']}: {src} key '{k}' has no catalogue entry (not tabulated)")
    return out


# ------------------------------------------------------------------ Word tables
def text(el):
    return "".join(el.itertext())


def find_tables(body, captions):
    """{CAPTION: tbl} for tables whose preceding caption names the model and 'Parameters', either order, any case
    (not 'Limits'). captions = [CAPTION, ...] or {CAPTION: regex} (e.g. "REGCA1": "REGCAU?1")."""
    pats = captions if isinstance(captions, dict) else {c: c for c in captions}
    found, prev = {}, []
    for el in body:
        if el.tag == W + "p":
            prev = (prev + [text(el)])[-3:]
        elif el.tag == W + "tbl":
            for cap, pat in pats.items():
                if any(re.search(rf"\b{pat}\b.*Parameters|Parameters.*\b{pat}\b", p, re.I) and "limits" not in p.lower()
                       for p in prev):
                    found.setdefault(cap, el)
            prev = []
    return found


def row_cells(tr):
    tcs = tr.findall("w:tc", NS)
    return tcs if len(tcs) >= 3 else None                 # header/footnote rows have other shapes


def shown_lines(tc):
    return [" ".join(text(p).split()) for p in tc.findall("w:p", NS)]


def set_value_cell(tc, lines):
    """Rewrite the value cell paragraphs, keeping the first paragraph's pPr and first run's rPr."""
    paras = tc.findall("w:p", NS)
    proto_p, proto_r = paras[0], paras[0].find("w:r", NS)
    rpr = proto_r.find("w:rPr", NS) if proto_r is not None else None
    for p in paras:
        tc.remove(p)
    for txt, unit in lines:
        p = etree.SubElement(tc, W + "p")
        for k, v in proto_p.attrib.items():
            if not k.startswith(W14):
                p.set(k, v)
        if proto_p.find("w:pPr", NS) is not None:
            p.append(copy.deepcopy(proto_p.find("w:pPr", NS)))
        for t, sup in ((txt + (" " if unit else ""), False), (f"({unit})", True)) if unit else ((txt, False),):
            r = etree.SubElement(p, W + "r")
            r_pr = copy.deepcopy(rpr) if rpr is not None else etree.Element(W + "rPr")
            for va in r_pr.findall("w:vertAlign", NS):
                r_pr.remove(va)
            if sup:
                etree.SubElement(r_pr, W + "vertAlign").set(W + "val", "superscript")
            if len(r_pr):
                r.append(r_pr)
            te = etree.SubElement(r, W + "t")
            te.text = t
            if t != t.strip():
                te.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")


def set_cell_text(tc, value):
    ts = tc.findall(".//w:t", NS)
    ts[0].text = value
    for t in ts[1:]:
        t.text = ""


def numbers(lines):
    return [float(m.group()) for m in (NUM.search(l.replace("(1)", "").replace("(2)", "")) for l in lines) if m]


def value_columns(tbl):
    """[(cell index, header text)] of the value columns to check; None when the table has no data rows."""
    rows = tbl.findall("w:tr", NS)
    body = next((tcs for tcs in map(row_cells, rows[1:]) if tcs and text(tcs[0]).strip()), None)
    if body is None:
        return None
    n = len(body)
    heads = [tr.findall("w:tc", NS) for tr in rows if len(tr.findall("w:tc", NS)) == n
             and not text(tr.findall("w:tc", NS)[0]).strip() or tr is rows[0]]
    names = {}
    for tcs in heads:
        if len(tcs) == n:
            for i in range(2, n):
                names[i] = " ".join(text(tcs[i]).split()) or names.get(i, "")
    return [(i, names.get(i, "")) for i in range(2, n) if not NOT_VALIDATED.search(names.get(i, ""))]


# ------------------------------------------------------------------ check / update one table
def process_table(tbl, cat, cols, update, log, src="DYD"):
    """cols = [(cell index, column name, {label: (param, lines)}), ...]: what each checked value column should show.
    Returns the number of changes made."""
    # Rows are matched by label (case-insensitive), or by key for single-value rows (e.g. 'refflg')
    # Indexed parameters (repc_d Qmax#) may be one row per unit instead (Qmax1, Qmax2, ...), matched by label or key.
    lookup, indexed, alt = {}, {}, set()
    for p in cat["params"]:
        lookup[p["label"].lower()] = p["label"]
        lookup.setdefault(p["key"] + ("#" if p["indexed"] else ""), p["label"])
        for a in p.get("alt_labels", []):
            lookup.setdefault(a.lower(), p["label"])
            alt.add(a.lower())
        if p["indexed"]:
            indexed[p["label"].lower().rstrip("#")] = p["label"]
            indexed.setdefault(p["key"], p["label"])
    by_label, per_unit, extra = {}, {}, []
    rows = tbl.findall("w:tr", NS)
    for tr in rows[1:]:
        tcs = row_cells(tr)
        if tcs:
            label = text(tcs[0]).strip()
            if not label:
                continue                                  # second header row (e.g. "| | Validated | Provided")
            hit = lookup.get(label.lower())
            m = re.fullmatch(r"(.*?)(\d+)", label)
            if hit:
                by_label[hit] = tr
            elif m and m.group(1).lower() in indexed:
                per_unit.setdefault(indexed[m.group(1).lower()], {})[int(m.group(2))] = tr
            else:
                extra.append(label)
                log(f"  extra row (not in catalogue): '{label}'")
    single = len(cols) == 1

    def show(want):
        return [t + (f' ({u})' if u else '') for t, u in want]

    def missing(name, desc, wants, anchor):
        """Log a missing row; on update insert it after anchor. Returns the new row (or None) and the change count.
        wants = [(cell index, column name, want)]."""
        if single:
            log(f"  MISSING row '{name}' -> {show(wants[0][2])}")
        else:
            log(f"  MISSING row '{name}' -> " + "; ".join(f"{c}: {show(w)}" for _, c, w in wants))
        if update and extra:
            log(f"    not inserted: resolve the extra row(s) {extra} first (a misspelt label would be duplicated)")
        elif update:
            anchor = anchor if anchor is not None else rows[1]
            tr = copy.deepcopy(anchor)
            for el in tr.iter():
                for a in [a for a in el.attrib if a.startswith(W14)]:
                    del el.attrib[a]
            tcs = row_cells(tr)
            set_cell_text(tcs[0], name)
            set_cell_text(tcs[1], desc)
            filled = {i for i, _, _ in wants}
            for i, _, want in wants:
                set_value_cell(tcs[i], want)
            for i in range(2, len(tcs)):
                if i not in filled:                       # e.g. a Provided column: nothing to put there
                    set_value_cell(tcs[i], [("", None)])
            anchor.addnext(tr)
            return tr, 1
        return None, 0

    def check_row(tr, name, wants):
        """Fix the row's label and values against the catalogue label and the model file. Returns the change count."""
        n = 0
        tcs = row_cells(tr)
        label = text(tcs[0]).strip()
        if label != name and label.lower() not in alt:
            log(f"  label '{label}' -> '{name}'")
            if update:
                set_cell_text(tcs[0], name)
                n += 1
        for i, col, want in wants:
            if i >= len(tcs):
                log(f"  {name}: row has no '{col}' cell")
                continue
            have = shown_lines(tcs[i])
            if numbers(have) != [float(t) for t, _ in want] or len(have) != len(want):
                log(f"  {name}{'' if single else f' [{col}]'}: report {have} -> {src} {show(want)}")
                if update:
                    set_value_cell(tcs[i], want)
                    n += 1
        return n

    changes, last = 0, None
    for p in cat["params"]:
        lab = p["label"]
        wants = [(i, c, exp[lab][1]) for i, c, exp in cols if lab in exp]
        if not wants:
            if lab in by_label or lab in per_unit:
                log(f"  row '{lab}' is not in the {src} (left in place)")
            continue
        tr = by_label.get(lab)
        if tr is None and lab in per_unit and single:     # one row per unit: Qmax1, Qmax2, ...
            col = wants[0][0]
            for txt, u in wants[0][2]:
                name = lab.replace("#", str(u))
                tr_u = per_unit[lab].get(u)
                if tr_u is None:
                    tr_u, n = missing(name, p["desc"], [(col, "", [(txt, None)])], last)
                else:
                    n = check_row(tr_u, name, [(col, "", [(txt, None)])])
                changes += n
                last = tr_u if tr_u is not None else last
            for u in sorted(set(per_unit[lab]) - {u for _, u in wants[0][2]}):
                log(f"  row '{lab.replace('#', str(u))}' is not in the {src} (left in place)")
            continue
        if tr is None:
            tr, n = missing(lab, p["desc"], wants, last)
            changes += n
            last = tr if tr is not None else last
            continue
        last = tr
        changes += check_row(tr, lab, wants)
    return changes


# ------------------------------------------------------------------ main
def locked(path):
    if not os.path.exists(path):
        return False
    try:
        open(path, "r+b").close()
        return False
    except PermissionError:
        return True


def main(argv, read_models, catalogue_dir, not_plant=(), src="DYD"):
    """report_tables command line: check | update REPORT MODELFILE [-o OUT] [--models ...]."""
    ap = argparse.ArgumentParser(description=f"Check / refresh model parameter tables in a Word report from a {src}")
    ap.add_argument("mode", choices=("check", "update"))
    ap.add_argument("report")
    ap.add_argument("models_file", metavar=src.lower())
    ap.add_argument("-o", "--out", help="output .docx (update mode)")
    ap.add_argument("--models", nargs="*", help="limit to these models (default: auto)")
    a = ap.parse_args(argv)
    if a.mode == "update":
        if not a.out or os.path.abspath(a.out).lower() == os.path.abspath(a.report).lower():
            sys.exit("update needs -o OUT.docx different from the input report")
        if locked(a.out):
            sys.exit(f"{a.out} is open in Word; close it first")

    log = print
    cats = load_catalogue(catalogue_dir)
    records = read_models(a.models_file)
    src_zip = zipfile.ZipFile(a.report)
    root = etree.fromstring(src_zip.read("word/document.xml"))
    body = root.find("w:body", NS)

    in_file = []
    for m, *_ in records:
        if m not in in_file:
            in_file.append(m)
    wanted = a.models or [m for m in in_file if m not in not_plant]
    tables = find_tables(body, {c["caption"]: c.get("caption_re", c["caption"]) for c in cats.values()})
    log(f"{src} models: {in_file}")
    log(f"Report tables found for: {sorted(tables)}")

    total = 0
    for m in wanted:
        if m not in cats:
            log(f"\n[{m}] no catalogue entry: skipped")
            continue
        cat = cats[m]
        if cat["caption"] not in tables:
            log(f"\n[{m}] no '{cat['caption']} ... Parameters' table in the report: skipped")
            continue
        recs = [r for r in records if r[0] == m]
        units = [r[3] for r in recs]
        if not units:
            log(f"\n[{m}] not in the {src}: skipped")
            continue
        log(f"\n[{m}] {len(units)} record(s)")
        tbl = tables[cat["caption"]]
        vcols = value_columns(tbl)
        warn = lambda s: log("  WARNING " + s)              # noqa: E731
        if not vcols:
            log("  no value column to check (no data rows, or only Provided columns): skipped")
            continue
        if len(vcols) == 1:
            cols = [(vcols[0][0], vcols[0][1], expected_rows(cat, units, warn, src))]
        elif len(vcols) == len(units):
            cols = []
            for (i, name), (_, bus, uid, unit) in zip(vcols, recs):
                log(f"  column '{name}' = {m} record at bus {bus}" + (f" [{uid}]" if uid else ""))
                cols.append((i, name, expected_rows(cat, [unit], warn, src)))
        else:
            log(f"  {len(vcols)} value columns {[n for _, n in vcols]} for {len(units)} record(s): can't tell which "
                "column is which record: skipped")
            continue
        n = process_table(tbl, cat, cols, a.mode == "update", log, src)
        log(f"  -> {n} change(s) made" if a.mode == "update" else "  (check only)")
        total += n
    for cap in sorted(tables):
        models = [k for k, c in cats.items() if c["caption"] == cap]
        if not any(k in in_file for k in models):
            log(f"\nNOTE: report has a {cap} table but the {src} has no {models[0]} record")

    if a.mode == "update":
        original = src_zip.read("word/document.xml")
        end = original.index(b"?>") + 2                            # keep Word's own XML declaration bytes
        sep = b"\r\n" if original[end:end + 2] == b"\r\n" else b""
        doc = original[:end] + sep + etree.tostring(root, encoding="UTF-8")
        with zipfile.ZipFile(a.out, "w") as out:
            for info in src_zip.infolist():
                data = doc if info.filename == "word/document.xml" else src_zip.read(info.filename)
                zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = info.external_attr
                out.writestr(zi, data)
        log(f"\nWrote {a.out} ({total} change(s))")
