"""Wiki health check (Karpathy's "lint"): the mechanical part. Changes nothing.

  python _tools/lint.py

Reports: broken [[links]], orphan pages (nothing links to them), pages missing from index.md, pages without
frontmatter (type / updated), module pages out of date with their code (sync_modules --check), "_To write_"
placeholders, lines with an odd number of backticks (a path that will render wrong), and removed modules.
The judgement part (contradictions, stale claims, concepts without a page) is for the LLM reading the pages.
Exit 1 when anything is found.
"""
import os
import re
import subprocess
import sys

WIKI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINK = re.compile(r"\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]")
SKIP_DIRS = {"_tools", ".obsidian", ".git", "__pycache__"}


def pages():
    out = {}
    for dirpath, dirs, files in os.walk(WIKI):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            if f.endswith(".md") and f != "CLAUDE.md":
                out[f[:-3]] = os.path.join(dirpath, f)
    return out


def main():
    ps = pages()
    texts = {n: open(p, encoding="utf-8").read() for n, p in ps.items()}
    problems = []
    inbound = {n: set() for n in ps}
    for n, t in texts.items():
        body = re.sub(r"```.*?```", "", t, flags=re.S)
        for target in LINK.findall(body):
            target = target.strip()
            if target in ps:
                if target != n:
                    inbound[target].add(n)
            else:
                problems.append(f"broken link  {n} -> [[{target}]]")
        if not t.startswith("---\n") or "\ntype:" not in t.split("---", 2)[1] or "\nupdated:" not in t.split("---", 2)[1]:
            problems.append(f"frontmatter  {n}: needs type and updated")
        if "_To write" in t:
            problems.append(f"placeholder  {n}: has a '_To write_' section")
        if "status: removed" in t:
            problems.append(f"removed      {n}: its source file is gone; delete the page once nothing links to it")
        in_code = False
        for i, line in enumerate(t.splitlines(), 1):
            if line.startswith("```"):
                in_code = not in_code
                continue
            if not in_code and line.count("`") % 2:
                problems.append(f"backticks    {n}:{i} odd number of backticks")
    for n, src in inbound.items():
        if not src and n not in ("index",):
            problems.append(f"orphan       {n}: nothing links to it")
    index = texts.get("index", "")
    listed = set(LINK.findall(index))
    for n in ps:
        if n not in listed and n != "index":
            problems.append(f"not indexed  {n}")
    sync = subprocess.run([sys.executable, os.path.join(WIKI, "_tools", "sync_modules.py"), "--check"],
                          capture_output=True, text=True)
    if sync.returncode:
        problems.append("modules      " + sync.stdout.strip())
    for p in problems:
        print(p)
    print(f"\n{len(ps)} pages, {sum(len(v) for v in inbound.values())} links in, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
