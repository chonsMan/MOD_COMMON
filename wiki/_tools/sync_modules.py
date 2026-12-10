"""Refresh the generated part of every module page in wiki/modules from the code (the raw layer, read only).

  python _tools/sync_modules.py            write / refresh pages, print what changed
  python _tools/sync_modules.py --check    change nothing; list pages that are missing or out of date (exit 1 if any)

A module page = frontmatter + the block between <!-- auto:start --> and <!-- auto:end --> (header, functions, imports,
imported by: all from the code) + whatever follows the block, which is hand-written and kept as is. A module whose
file is gone keeps its page, flagged `status: removed` (lint lists it; delete it by hand once nothing links to it).
"""
import ast
import datetime
import hashlib
import os
import re
import sys
import warnings

warnings.simplefilter("ignore", SyntaxWarning)       # the code's own regex strings; not ours to fix

WIKI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(WIKI))                      # ...\PycharmProjects
PAGES = os.path.join(WIKI, "modules")
SOURCES = [                                                        # (folder, module prefix, area)
    (os.path.join(ROOT, "MOD_PSSE", "04_GUI_V1"), "", "app"),
    (os.path.join(ROOT, "MOD_PSSE", "03_COMMON_SCRIPTS"), "scripts.", "standalone"),
    (os.path.join(ROOT, "MOD_COMMON", "mod_runner"), "mod_runner.", "shared"),
]
START, END = "<!-- auto:start -->", "<!-- auto:end -->"
TODAY = datetime.date.today().isoformat()


def modules():
    out = {}
    for folder, prefix, area in SOURCES:
        for dirpath, dirs, files in os.walk(folder):
            dirs[:] = [d for d in dirs if d not in ("__pycache__", "profiles", "plans") and not d.startswith(".")]
            for f in files:
                if not f.endswith(".py"):
                    continue
                path = os.path.join(dirpath, f)
                rel = os.path.relpath(path, folder)[:-3].replace(os.sep, ".")
                if rel.endswith("__init__"):
                    if os.path.getsize(path) == 0:
                        continue
                    rel = rel[:-9] or "__init__"
                out[prefix + rel] = (path, area)
    return out


def header(src):
    """The file's # header block: {field: text} (Title, Purpose, Notes, Usage ...)."""
    fields, key = {}, None
    for line in src.splitlines()[:80]:
        if not line.startswith("#"):
            if fields:
                break
            continue
        body = line.lstrip("#").rstrip()
        if not body.strip() or set(body.strip()) <= {"#"}:
            continue
        m = re.match(r"\s*([A-Z][A-Za-z ]{1,20}):\s*(.*)", body)
        if m and m.group(1) in ("Title", "Author", "Version", "Purpose", "Notes", "Usage", "Written by", "Date",
                                "Inputs", "Outputs", "Instructions"):
            key = m.group(1)
            fields[key] = m.group(2).strip()
        elif key:
            fields[key] += "\n" + body.strip()
    return fields


def outline(tree):
    items = []
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            doc = (ast.get_docstring(n) or "").strip().split("\n")[0][:140]
            kind = "class" if isinstance(n, ast.ClassDef) else "def"
            items.append((kind, n.name, n.lineno, doc))
    return items


def imports(tree, me, known):
    """Wiki modules this one imports (by name, resolved against the known module names)."""
    found = set()
    pkg = me.rsplit(".", 1)[0] if "." in me else ""
    for n in ast.walk(tree):
        names = []
        if isinstance(n, ast.Import):
            names = [a.name for a in n.names]
        elif isinstance(n, ast.ImportFrom):
            base = n.module or ""
            if n.level:
                parts = pkg.split(".") if pkg else []
                parts = parts[:len(parts) - (n.level - 1)] if n.level > 1 else parts
                base = ".".join([p for p in parts if p] + ([base] if base else []))
            names = [base] + [f"{base}.{a.name}" if base else a.name for a in n.names]
        for name in names:
            for cand in (name, "scripts." + name):
                if cand in known and cand != me:
                    found.add(cand)
    return sorted(found)


def md_safe(text):
    """Paths and <placeholders> as code spans (markdown would eat the backslashes and hide <tags>); other < escaped."""
    out = []
    for token in re.split(r"(\s+)", text):
        if token.strip() and ("\\" in token or "<" in token) and "`" not in token:
            m = re.match(r"^([(\[\"']*)(.*?)([)\]\"'.,;:]*)$", token)
            lead, core, trail = m.groups()
            if "\\" in core or re.search(r"<\w", core):
                token = f"{lead}`{core}`{trail}"
            else:
                token = token.replace("<", "&lt;")
        out.append(token)
    return "".join(out)


def render(name, path, area, src, tree, known, used_by):
    h = header(src)
    rel = os.path.relpath(path, ROOT)
    lines = [START, f"**Source:** [{rel}](file:///{path.replace(os.sep, '/')})  ·  {len(src.splitlines())} lines"
             + (f"  ·  {h['Version']}" if h.get("Version") else ""), ""]
    for k in ("Purpose", "Usage", "Notes", "Instructions"):
        if h.get(k):
            text = md_safe(h[k]).replace("\n", "\n> ")
            lines += [f"> **{k}:** {text}", ">"]
    if lines[-1] == ">":
        lines.pop()
    out = imports(tree, name, known)
    lines += ["", "**Imports:** " + (", ".join(f"[[{m}]]" for m in out) or "nothing in the wiki"),
              "**Imported by:** " + (", ".join(f"[[{m}]]" for m in sorted(used_by)) or "nothing in the wiki"), ""]
    items = outline(tree)
    if items:
        lines += ["| | Name | Line | First docstring line |", "|---|---|---|---|"]
        lines += [f"| {k} | `{n}` | {ln} | {md_safe(d).replace('|', '/')} |" for k, n, ln, d in items]
    lines.append(END)
    return "\n".join(lines), out


def front(name, path, area, digest, old):
    keep = {}
    if old:
        m = re.match(r"---\n(.*?)\n---\n", old, re.S)
        if m:
            for ln in m.group(1).splitlines():
                if ln.startswith("tags:") or ln.startswith("aliases:"):
                    keep[ln.split(":")[0]] = ln
    tags = keep.get("tags", f"tags: [module, {area}]")
    return "\n".join(["---", "type: module", f"module: {name}", f"area: {area}",
                      f"source: {os.path.relpath(path, ROOT)}", f"source_sha: {digest}", f"updated: {TODAY}", tags]
                     + ([keep["aliases"]] if "aliases" in keep else []) + ["---", ""])


def main(check=False):
    mods = modules()
    known = set(mods)
    parsed, deps = {}, {}
    for name, (path, area) in mods.items():
        src = open(path, encoding="utf-8", errors="replace").read()
        try:
            tree = ast.parse(src)
        except SyntaxError:
            tree = ast.parse("")
        parsed[name] = (path, area, src, tree)
        deps[name] = imports(tree, name, known)
    used = {n: set() for n in mods}
    for n, ds in deps.items():
        for d in ds:
            used[d].add(n)
    os.makedirs(PAGES, exist_ok=True)
    stale = []
    for name, (path, area, src, tree) in sorted(parsed.items()):
        page = os.path.join(PAGES, name + ".md")
        old = open(page, encoding="utf-8").read() if os.path.isfile(page) else ""
        block, _ = render(name, path, area, src, tree, known, used[name])
        digest = hashlib.sha1((src + block).encode()).hexdigest()[:12]
        if f"source_sha: {digest}" in old:
            continue
        stale.append(name)
        if check:
            continue
        hand = old.split(END, 1)[1].lstrip("\n") if END in old else (
            f"\n## In context\n\n_To write: what this module is for in the app, how it fits with its neighbours, "
            f"gotchas. Link concepts, e.g. [[overview]]._\n")
        title = f"# {name}\n\n"
        open(page, "w", encoding="utf-8", newline="\n").write(
            front(name, path, area, digest, old) + title + block + "\n" + ("\n" if not hand.startswith("\n") else "") + hand)
    gone = []
    for f in os.listdir(PAGES):
        n = f[:-3]
        if f.endswith(".md") and n not in mods:
            text = open(os.path.join(PAGES, f), encoding="utf-8").read()
            if "status: removed" not in text:
                gone.append(n)
                if not check:
                    open(os.path.join(PAGES, f), "w", encoding="utf-8", newline="\n").write(
                        text.replace("type: module\n", "type: module\nstatus: removed\n", 1))
    print(f"{len(mods)} modules; {'out of date' if check else 'refreshed'}: {', '.join(stale) or 'none'}"
          + (f"; source gone: {', '.join(gone)}" if gone else ""))
    return 1 if check and (stale or gone) else 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv))
