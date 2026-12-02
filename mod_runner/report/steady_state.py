#######################################################################################################################
# Title:   steady_state.py
# Purpose: CHECK (never change) the steady-state tables of an existing Word report against the SAV (and model file):
#            "Generator Parameters in Load Flow Model"  (Table 4-1) vs SAV generators
#            "Branch Parameters in Load Flow Model"     (Table 4-2) vs SAV transformers / line sections
#            "... Standard Library Models ..."          (Table 4-3) vs the DYD / DYR models     (only with a model file)
#          Shared by both apps; each app's 07_REPORT_TABLES\steady_state_check.py passes its SAV reader (PSLF / psspy)
#          and model-file reader to main().
# Rules:   - Every value is compared at the number of decimals the report shows (0.033782 vs SAV rounded to 6 dp).
#          - Report names (e.g. CRMBT1) are linked to SAV generators through Table 4-1: Generator ID + Base MVA
#            + Base kV pick one online SAV generator. Table 4-2 rows are then checked only against the elements on
#            that generator's path to the grid (slack bus), so two identical pad-mounts can't be confused. Rows for
#            "ALL" / "---" are checked against elements shared by every generator's path.
#          - Table 4-1: Pmax/Pmin from the SAV; Qmax = sqrt(Mbase^2 - Pmax^2), Qmin = -Qmax (the reports' footnote).
#            With sav_q_ok (PSS(R)E) the SAV's own Qmax / Qmin (QT / QB) is accepted too.
#          - Table 4-2: transformers use Zps converted from Tbase to the row's MVA base (default 100); sections are on
#            the system base. A row may also match consecutive line sections summed (an equivalent collector).
#          - Table 4-3: a model's MVA base is its record's mva / mvab; with mva_from_sav (PSS(R)E) also the MBASE of
#            the machine the record is on.
#          SAV dict: {"sbase", "buses": [{bus, name, kv, type (0 = slack)}], "gens": [{bus, id, st, mbase, pmax, pmin,
#          qmax, qmin}], "secs": [{from, to, ck, st, r, x, b}], "xfmrs": [{from, to, ck, st, tbase, r, x, tert}]}.
#          Design notes: MOD_PSLF\06_MARKDOWN\Steady_State_Report_Tables.md
#######################################################################################################################
import argparse
import json
import math
import re
import zipfile
from collections import deque

from lxml import etree

from mod_runner.report.tables import NS, NUM, W, text

CAPTIONS = {"gen": r"Generator Parameters in Load Flow", "branch": r"Branch Parameters in Load Flow",
            "models": r"Standard Library Models"}
XFMR_LABEL = re.compile(r"transformer|xfmr|\bmpt\b|\bgsu\b", re.I)
PAD_LABEL = re.compile(r"pad|gsu|step.?up|inverter", re.I)
SHARED = {"all", "---", "--", "-", "n/a", ""}


# ------------------------------------------------------------------ network paths
def branch_edges(sav):
    """In-service branches as edges; sections of one branch (same from/to/ck) are summed."""
    edges = {}
    for s in sav["secs"]:
        if s["st"] == 0:
            continue
        key = ("sec", min(s["from"], s["to"]), max(s["from"], s["to"]), s["ck"])
        e = edges.setdefault(key, {"kind": "sec", "a": s["from"], "b": s["to"], "ck": s["ck"], "r": 0.0, "x": 0.0,
                                   "bb": 0.0})
        e["r"] += s["r"]
        e["x"] += s["x"]
        e["bb"] += s["b"]
    for t in sav["xfmrs"]:
        if t["st"] != 0:
            edges[("xf", t["from"], t["to"], t["ck"])] = {"kind": "xf", "a": t["from"], "b": t["to"], "ck": t["ck"],
                                                         "r": t["r"], "x": t["x"], "bb": 0.0, "tbase": t["tbase"]}
    return list(edges.values())


def path_to_slack(edges, start, slack):
    """Edges on the shortest path start -> slack, in order from the generator (None if not connected)."""
    adj = {}
    for e in edges:
        adj.setdefault(e["a"], []).append((e["b"], e))
        adj.setdefault(e["b"], []).append((e["a"], e))
    prev = {start: None}
    q = deque([start])
    while q:
        n = q.popleft()
        if n == slack:
            break
        for m, e in adj.get(n, []):
            if m not in prev:
                prev[m] = (n, e)
                q.append(m)
    if slack not in prev:
        return None
    out, n = [], slack
    while prev[n] is not None:
        n, e = prev[n]
        out.append(e)
    return out[::-1]


def describe(e):
    return f"{'xfmr' if e['kind'] == 'xf' else 'section'} {e['a']}-{e['b']} [{e['ck']}]"


def candidates(path, kind, pad, gen_buses):
    """(label, r, x, b, tbase) options on a path: single elements of the kind, plus summed runs of sections.
    pad=True/False keeps only transformers that do / don't connect to a generator bus."""
    out = []
    if kind == "xf":
        for e in path:
            if e["kind"] == "xf" and (pad is None or (e["a"] in gen_buses or e["b"] in gen_buses) == pad):
                out.append((describe(e), e["r"], e["x"], 0.0, e["tbase"]))
        return out
    for i in range(len(path)):
        run = []
        for e in path[i:]:
            if e["kind"] != "sec":
                break
            run.append(e)
            name = describe(run[0]) if len(run) == 1 else " + ".join(describe(x) for x in run)
            out.append((name, sum(x["r"] for x in run), sum(x["x"] for x in run), sum(x["bb"] for x in run), None))
    return out


def closest(cands, shown, mva, sbase):
    """(n_matching_values, error, name, values on the row's base) of the best candidate, or None."""
    best = None
    for name, r, x, b, tbase in cands:
        k = mva / tbase if tbase else mva / sbase
        vals = (r * k, x * k, b / k)
        score = sum(same(s, v) for s, v in zip(shown, vals))
        err = sum(abs(v - (num(s) or 0.0)) for s, v in zip(shown, vals))
        if best is None or (score, -err) > (best[0], -best[1]):
            best = (score, err, name, vals)
    return best


# ------------------------------------------------------------------ comparing at the report's decimals
def decimals(s):
    m = NUM.search(s)
    if not m or "e" in m.group().lower():
        return None
    return len(m.group().split(".")[1]) if "." in m.group() else 0


def num(s):
    m = NUM.search(s)
    return float(m.group()) if m else None


def same(shown, value):
    """True when value rounded to the decimals shown equals the shown number."""
    d = decimals(shown)
    return d is not None and f"{value:.{d}f}" == f"{num(shown):.{d}f}"


def as_shown(shown, value):
    d = decimals(shown)
    return f"{value:.{d}f}" if d is not None else f"{value:g}"


# ------------------------------------------------------------------ Word tables
def find_tables(body):
    found, prev = {}, []
    for el in body:
        if el.tag == W + "p":
            prev = (prev + [text(el)])[-3:]
        elif el.tag == W + "tbl":
            for key, cap in CAPTIONS.items():
                if key not in found and any(re.search(cap, p, re.I) for p in prev):
                    found[key] = el
            prev = []
    return found


def cell_lines(tc):
    return [" ".join(text(p).split()) for p in tc.findall("w:p", NS) if text(p).strip()]


def read_table(tbl):
    """(header texts, rows of cell-text lists). vMerge continuation cells take the value above; rows with a
    different cell count than the header (the footnote row) are dropped."""
    rows = tbl.findall("w:tr", NS)
    header = [" ".join(cell_lines(tc)) for tc in rows[0].findall("w:tc", NS)]
    out, above = [], None
    for tr in rows[1:]:
        tcs = tr.findall("w:tc", NS)
        if len(tcs) != len(header):
            continue
        cells = []
        for i, tc in enumerate(tcs):
            vm = tc.find("w:tcPr/w:vMerge", NS)
            cont = vm is not None and vm.get(W + "val") in (None, "continue")
            cells.append(above[i] if cont and above else " ".join(cell_lines(tc)))
        out.append(cells)
        above = cells
    return header, out


def column(header, pattern):
    for i, h in enumerate(header):
        if re.search(pattern, re.sub(r"\(\d\)", "", h), re.I):
            return i
    return None


# ------------------------------------------------------------------ Table 4-1
def check_generators(tbl, sav, log, sav_q_ok=False):
    """Returns {report name: SAV generator} for the rows that could be linked."""
    header, rows = read_table(tbl)
    c = {k: column(header, p) for k, p in (("name", r"name"), ("id", r"\bid\b"), ("mva", r"mva"),
                                            ("kv", r"\bkv\b"), ("pmax", r"pmax"), ("pmin", r"pmin"),
                                            ("qmax", r"qmax"), ("qmin", r"qmin"))}
    kv = {b["bus"]: b["kv"] for b in sav["buses"]}
    slack = {b["bus"] for b in sav["buses"] if b["type"] == 0}
    online = [g for g in sav["gens"] if g["st"] != 0 and g["bus"] not in slack]
    links, issues, rows_by_name = {}, 0, {}
    for row in rows:
        name = row[c["name"]] if c["name"] is not None else "?"
        hits = [g for g in online
                if (c["id"] is None or g["id"] == row[c["id"]].strip())
                and (c["mva"] is None or same(row[c["mva"]], g["mbase"]))
                and (c["kv"] is None or same(row[c["kv"]], kv[g["bus"]]))]
        if len(hits) != 1:
            issues += 1
            near = [g for g in online if c["id"] is None or g["id"] == row[c["id"]].strip()]
            log(f"  DIFF {name}: {'no' if not hits else 'more than one'} online SAV generator with this ID/MVA/kV. "
                + ("Same ID: " + ", ".join(f"bus {g['bus']} [{g['id']}] {g['mbase']} MVA {kv[g['bus']]} kV"
                                         for g in near) if near else ""))
            continue
        g = hits[0]
        links[name] = g
        rows_by_name[name] = row
        log(f"  {name} = SAV bus {g['bus']} [{g['id']}]")
        qcalc = math.sqrt(max(g["mbase"] ** 2 - g["pmax"] ** 2, 0.0))
        for key, want, note in (("pmax", g["pmax"], ""), ("pmin", g["pmin"], ""),
                                ("qmax", qcalc, f" (= sqrt(Mbase^2 - Pmax^2); SAV Qmax field {g['qmax']})"),
                                ("qmin", -qcalc, f" (= -Qmax calc; SAV Qmin field {g['qmin']})")):
            if c[key] is None:
                continue
            shown = row[c[key]]
            if same(shown, want):
                log(f"    ok   {key:4s} {shown}")
            elif sav_q_ok and key in ("qmax", "qmin") and same(shown, g[key]):
                log(f"    ok   {key:4s} {shown} (the SAV's own {key.capitalize()}, not sqrt(Mbase^2 - Pmax^2))")
            else:
                issues += 1
                extra = ""
                if key in ("qmax", "qmin") and c["pmax"] is not None and num(row[c["pmax"]]) is not None:
                    q_rep = math.sqrt(max(g["mbase"] ** 2 - num(row[c["pmax"]]) ** 2, 0.0))
                    if same(shown, q_rep if key == "qmax" else -q_rep):
                        extra = " [consistent with the report's own Pmax]"
                log(f"    DIFF {key:4s} report {shown}  SAV {as_shown(shown, want)}{note}{extra}")
    def expected(h):
        q = math.sqrt(max(h["mbase"] ** 2 - h["pmax"] ** 2, 0.0))
        return {"pmax": h["pmax"], "pmin": h["pmin"], "qmax": q, "qmin": -q}

    keys = [k for k in ("pmax", "pmin", "qmax", "qmin") if c[k] is not None]
    for name, g in links.items():
        row = rows_by_name[name]
        if not keys or all(same(row[c[k]], expected(g)[k]) for k in keys):
            continue
        for other, h in links.items():
            if other != name and all(same(row[c[k]], expected(h)[k]) for k in keys):
                log(f"  NOTE {name}'s Pmax/Pmin/Qmax/Qmin are {other}'s (SAV bus {h['bus']}): rows swapped?")
    for g in online:
        if g not in links.values():
            issues += 1
            log(f"  DIFF online SAV generator bus {g['bus']} [{g['id']}] {g['mbase']} MVA is not in the table")
    return links, issues


# ------------------------------------------------------------------ Table 4-2
def check_branches(tbl, sav, links, log):
    header, rows = read_table(tbl)
    c = {k: column(header, p) for k, p in (("name", r"name"), ("base", r"base"), ("r", r"^\s*R\d?\b"),
                                            ("x", r"^\s*X\d?\b"), ("b", r"^\s*B\d?\b"))}
    if c["name"] is None:                       # PSS(R)E reports: "Branch | Base | R | X | B"
        c["name"] = column(header, r"branch")
    c["gen"] = next((i for i, h in enumerate(header) if i != c["name"] and re.search(r"gen", h, re.I)), None)
    squash = lambda s: re.sub(r"[\s_-]", "", s).lower()     # noqa: E731
    slack = next(b["bus"] for b in sav["buses"] if b["type"] == 0)
    edges = branch_edges(sav)
    paths = {}
    for name, g in links.items():
        p = path_to_slack(edges, g["bus"], slack)
        if p is None:
            log(f"  WARNING {name}: no in-service path from bus {g['bus']} to the slack bus {slack}")
        else:
            paths[name] = p
    shared = [e for e in (next(iter(paths.values())) if paths else []) if all(e in p for p in paths.values())]
    # each generator's own part of its path (the shared part is a suffix, so what's left stays contiguous)
    own = {n: ([e for e in p if e not in shared] if len(paths) > 1 else p) for n, p in paths.items()}
    gen_buses = {g["bus"] for g in links.values()}
    issues, used = 0, []
    for row in rows:
        label, gen = row[c["name"]], (row[c["gen"]] if c["gen"] is not None else "").strip()
        if c["gen"] is None:                    # no Generator column: the unit named in the label ("GT1 PV ...")
            gen = next((n for n in links if squash(n) in squash(label)), "")
        mva = re.search(r"([\d.]+)\s*MVA", row[c["base"]], re.I) if c["base"] is not None else None
        mva = float(mva.group(1)) if mva else sav["sbase"]
        is_xf = bool(XFMR_LABEL.search(label))
        pad = (True if PAD_LABEL.search(label) else False) if is_xf else None
        if gen not in paths:                        # "Wing - GEN EQ" in 4-2 = "Wing-GEN EQ" in 4-1
            gen = next((n for n in paths if squash(n) == squash(gen)), gen)
        if gen.lower() in SHARED:
            path, who = shared, "shared path"
        elif gen in paths:
            path, who = paths[gen], gen
        else:
            issues += 1
            log(f"  DIFF {label} / {gen}: '{gen}' is not a generator linked in Table 4-1")
            continue
        shown = [row[c[k]] for k in ("r", "x", "b")]
        kind = "xf" if is_xf else "sec"
        if path is shared:
            best = closest(candidates(shared, kind, pad, gen_buses), shown, mva, sav["sbase"])
        else:
            # the generator's own elements first; an exact match on the shared part also counts
            best = closest(candidates(own[gen], kind, pad, gen_buses), shown, mva, sav["sbase"])
            whole = closest(candidates(path, kind, pad, gen_buses), shown, mva, sav["sbase"])
            if best is None or (whole is not None and whole[0] == 3 and best[0] < 3):
                best = whole
        tag = f"{label} / {gen or '-'} ({mva:g} MVA base)"
        if best is not None:
            used.append(best[2])                    # covered by a row (even if its values differ)
        if best is None:
            issues += 1
            log(f"  DIFF {tag}: no {'transformer' if is_xf else 'line section'} on the {who}")
        elif best[0] == 3:
            log(f"  ok   {tag}: {' / '.join(shown)} = {best[2]}")
        else:
            issues += 1
            log(f"  DIFF {tag}: report {' / '.join(shown)}  closest {best[2]} "
                f"{' / '.join(as_shown(s, v) for s, v in zip(shown, best[3]))}")
            for other in own:
                hit = other != gen and closest(candidates(own[other], kind, pad, gen_buses), shown, mva, sav["sbase"])
                if hit and hit[0] == 3:
                    log(f"       -> these values match {other}'s {hit[2]}")
    on_paths = []
    for p in paths.values():
        for e in p:
            if e not in on_paths:
                on_paths.append(e)
    for e in on_paths:
        if not any(describe(e) in u for u in used):
            log(f"  NOTE {describe(e)} (R {e['r']:.6g}, X {e['x']:.6g}, B {e['bb']:.6g}) is on a generator path but "
                "not matched by any row")
    return issues


# ------------------------------------------------------------------ Table 4-3
def check_models(tbl, records, links, log, sav=None, not_plant=(), src="DYD"):
    """records from the app's model-file reader. With sav, a record's MVA base may also be its machine's MBASE."""
    header, rows = read_table(tbl)
    cm = column(header, r"model")
    cmva = column(header, r"mva")
    plant_buses = {g["bus"] for g in links.values()}
    mbase = {(g["bus"], g["id"]): g["mbase"] for g in sav["gens"]} if sav else {}
    in_file = {}
    for m, bus, uid, params in records:
        if m in not_plant or (bus is not None and uid is not None and bus not in plant_buses):   # uid None = bus model
            continue
        vals = [float(params[k]) for k in ("mva", "mvab") if k in params]
        if (bus, uid) in mbase:
            vals.append(mbase[(bus, uid)])
        in_file.setdefault(m.lower(), []).extend(vals)
    issues, listed = 0, set()
    for row in rows:
        m = row[cm].strip().lower()
        listed.add(m)
        if m not in in_file:
            issues += 1
            log(f"  DIFF {row[cm]}: not a plant model in the {src}")
            continue
        if cmva is not None and num(row[cmva]) is not None:
            vals = in_file[m]
            if any(same(row[cmva], v) for v in vals):
                log(f"  ok   {row[cm]} MVA base {row[cmva]}")
            else:
                issues += 1
                log(f"  DIFF {row[cm]} MVA base: report {row[cmva]}  {src} {sorted(set(vals))}")
        else:
            log(f"  ok   {row[cm]}")
    for m in in_file:
        if m not in listed:
            issues += 1
            log(f"  DIFF {src} plant model {m} is not in the table")
    return issues


# ------------------------------------------------------------------ main
def main(argv, read_sav, read_models, sim="PSLF", src="DYD", not_plant=(), sav_q_ok=False, mva_from_sav=False):
    """steady_state_check command line: REPORT SAV [--dyd/--dyr FILE] [--save-json JSON]."""
    ap = argparse.ArgumentParser(description=f"Check report Tables 4-1..4-3 against the SAV (and {src}). "
                                             "Changes nothing.")
    ap.add_argument("report")
    ap.add_argument("sav", help=f".sav (read with {sim}) or a JSON written by --save-json")
    ap.add_argument("--" + src.lower(), dest="models_file", help=f"{src} for the {sim} models table")
    ap.add_argument("--save-json", help=f"also write the SAV data read from {sim} to this JSON")
    a = ap.parse_args(argv)
    log = print

    if a.sav.lower().endswith(".json"):
        with open(a.sav) as fh:
            sav = json.load(fh)
    else:
        log(f"Reading {a.sav} with {sim} ...")
        sav = read_sav(a.sav)
        if a.save_json:
            with open(a.save_json, "w") as fh:
                json.dump(sav, fh, indent=1)
    body = etree.fromstring(zipfile.ZipFile(a.report).read("word/document.xml")).find("w:body", NS)
    tables = find_tables(body)
    total = 0

    log("\n[Generator Parameters in Load Flow Model]")
    links = {}
    if "gen" in tables:
        links, n = check_generators(tables["gen"], sav, log, sav_q_ok)
        total += n
    else:
        log("  table not found")
    log("\n[Branch Parameters in Load Flow Model]")
    if "branch" in tables:
        total += check_branches(tables["branch"], sav, links, log)
    else:
        log("  table not found")
    if a.models_file:
        log(f"\n[{sim} Standard Library Models]")
        if "models" in tables:
            total += check_models(tables["models"], read_models(a.models_file), links, log,
                                  sav if mva_from_sav else None, not_plant, src)
        else:
            log("  table not found")
    log(f"\n{total} difference(s)" if total else "\nNo differences.")
    return 1 if total else 0
