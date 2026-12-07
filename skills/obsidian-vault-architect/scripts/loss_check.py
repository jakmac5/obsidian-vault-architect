#!/usr/bin/env python3
"""Prove a restructuring lost no facts: compare URLs, inline code and numbers in the
vault's notes before (a git revision) and now (the working tree). Stdlib only.

Usage (run from anywhere inside the git repo that holds the vault):
    python loss_check.py <vault_dir> <before_rev>

Prints every URL, `inline code` span and number present before and missing now
(a code span counts as kept when its text still appears anywhere, e.g. in a property).
Each one is either a real loss to restore, or a deliberate removal you name in the report.
Drawings (.excalidraw.md) and .obsidian are ignored.

Exit codes: 0 nothing lost, 1 something lost, 2 the check could not run (git error,
unknown revision, no notes found at that revision).
"""
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")

PATTERNS = {
    "url": r"https?://[^\s)>\]|]+",
    "code": r"`[^`\n]+`",
    "number": r"(?<![\w.])\d+(?:[.,]\d+)*(?![\w])",
}


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(2)  # 2, not 1: a check that could not run must never look like "0 lost"


def git(args, cwd):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        fail(f"git {' '.join(args)}: {r.stderr.strip() or 'exit ' + str(r.returncode)}")
    return r.stdout


def wanted(path):
    return path.endswith(".md") and not path.endswith(".excalidraw.md") and "/.obsidian/" not in f"/{path}"


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    vault, rev = os.path.abspath(sys.argv[1]), sys.argv[2]
    if not os.path.isdir(vault):
        fail(f"not a folder: {vault}")
    top = git(["rev-parse", "--show-toplevel"], vault).strip()
    # Ask git for the vault's place in the repo: a relpath against `top` breaks when the
    # two spellings differ (Windows 8.3 short names, letter case, macOS /var -> /private/var).
    prefix = git(["rev-parse", "--show-prefix"], vault).strip()
    if subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}"], cwd=vault,
                      capture_output=True).returncode:
        fail(f"no such revision: {rev}")
    before = ""
    notes = 0
    listing = git(["ls-tree", "-r", "-z", "--name-only", rev, "--", prefix or "."], top)
    for f in listing.split("\0"):  # -z: raw paths, no quoting of non-ASCII names
        if f and wanted(f):
            before += git(["show", f"{rev}:{f}"], top) + "\n"
            notes += 1
    if not notes:
        fail(f"no notes under '{prefix or '.'}' at {rev}: wrong vault folder or revision?")
    after = ""
    for root, dirs, files in os.walk(vault):
        dirs[:] = [d for d in dirs if d not in {".obsidian", ".trash", ".git"}]
        for name in files:
            p = os.path.join(root, name)
            if wanted(p.replace(os.sep, "/")):
                with open(p, encoding="utf-8") as fh:
                    after += fh.read() + "\n"
    total = 0
    for kind, rx in PATTERNS.items():
        lost = sorted(set(re.findall(rx, before)) - set(re.findall(rx, after)))
        if kind == "code":  # a path moved from `code` into a property is not lost
            lost = [c for c in lost if c.strip("`") not in after]
        total += len(lost)
        print(f"{kind}: {len(lost)} lost")
        for item in lost:
            print(f"  {item}")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
