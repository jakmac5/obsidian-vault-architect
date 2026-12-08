#!/usr/bin/env python3
"""Check an Obsidian vault against the vault model. Read-only, stdlib only.

Usage:
  python check_vault.py <vault_dir> [--type-key type] [--area-key area]
                        [--templates Templates] [--raw-dirs Inbox,Archive] [--resources Resources]
                        [--allowed-root Start.md,Tasks.md] [--extra CLAUDE.md,.claude]
                        [--project <folder holding CLAUDE.md>]

Reports, one line per problem:
  BROKEN      [[link]] whose target file does not exist
  HEADING     [[note#heading]] whose heading does not exist, compared as Obsidian does
              (case and punctuation ignored; in [[note#A#B]] every part must exist; also
              catches project notes that embed a missing task-list section); block
              references [[note#^id]] are not checked
  YAML        frontmatter that does not parse, incl. a Windows path in double quotes
  NO-TYPE     note without the type property (invisible to every map and Base);
              notes in --raw-dirs (raw captures, archive) are exempt
  NO-AREA     knowledge/project/map note without the area property (notes in --resources,
              knowledge that fits no area, are exempt)
  BASE        .base file or ```base block that does not parse (needs PyYAML; skipped without it)
  PLACEHOLDER an unfilled {{...}} left from the skill's assets: anywhere outside Templates
              and in the --extra files/folders (relative to --project; skills listed in
              <project>/skills-lock.json are third-party and skipped); code in notes is
              ignored; inside Templates only {{date..}}, {{time..}}, {{title}}, {{AREA}} may stay
  ENCODING    note that is not UTF-8 (e.g. saved as Windows-1250); Obsidian shows it garbled
  LOOSE       note lying in the vault root outside --allowed-root
Exit code 1 when any problem except LOOSE is found, 2 when the vault folder does not exist
or holds no notes (a wrong path must never read as a clean vault).
"""
import argparse
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

try:
    import yaml  # optional: only for Bases syntax
except ImportError:
    yaml = None

SKIP_DIRS = {".obsidian", ".trash", ".git", ".claude"}
# Obsidian matches [[note#heading]] after turning these characters into spaces and
# collapsing whitespace, ignoring case: "Step 1: Install" is linked as "Step 1 Install".
HEAD_STRIP = re.compile(r'[!"#$%&()*+,.:;<=>?@^`{|}~/\[\]\\]')
# [[target#heading|alias]]; inside a table the alias bar is written \|, any other backslash is text
LINK = re.compile(r"!?\[\[((?:[^\]|#^\\]|\\(?!\|))*)(#(?:[^\]|\\]|\\(?!\|))*)?(?:\\?\|[^\]]*)?\]\]")


def norm_heading(h):
    return " ".join(HEAD_STRIP.sub(" ", h).split()).lower()


def walk(vault):
    for root, dirs, files in os.walk(vault):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            yield os.path.relpath(os.path.join(root, f), vault).replace(os.sep, "/")


class NotUtf8(Exception):
    pass


def read(vault, rel, strict=True):
    """Read a note as UTF-8; a byte order mark is dropped, as Obsidian does."""
    with open(os.path.join(vault, rel), "rb") as fh:
        data = fh.read()
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError as e:
        if strict:
            raise NotUtf8(f"not UTF-8 (byte 0x{data[e.start]:02x} at offset {e.start})") from None
        return data.decode("utf-8-sig", "replace")


def split_frontmatter(text):
    if not text.startswith("---"):
        return None, text
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n?", text, re.S)
    if not m:
        return "", text
    return m.group(1), text[m.end():]


def parse_frontmatter(block):
    """Minimal YAML subset: `key: value`, `key: [a, b]`, `key:` + `  - item` lists.
    Returns (dict, error or None)."""
    data, key = {}, None
    # blank list items ("  - ") count as missing values
    for n, line in enumerate(block.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        item = re.match(r"^\s+-\s*(.*)$", line)
        if line[:1].isspace() and not item:
            continue  # continuation of a multi-line value or nested map: not checked
        if item and key is not None:
            if not isinstance(data.get(key), list):
                data[key] = []
            v = item.group(1).strip().strip("'\"")
            if v:
                data[key].append(v)
            continue
        kv = re.match(r"^([^\s:][^:]*):(?:\s+(.*))?$", line)
        if not kv:
            return data, f"line {n}: cannot parse `{line.strip()}`"
        key, val = kv.group(1).strip(), (kv.group(2) or "").strip()
        if val.startswith('"') and "\\" in val and not re.fullmatch(r'"(?:[^"\\]|\\["\\/bfnrtu0-9a-fA-F])*"', val):
            return data, f"line {n}: backslash inside double quotes (write Windows paths in single quotes)"
        if val.startswith("[") and val.endswith("]"):
            data[key] = [v.strip().strip("'\"") for v in val[1:-1].split(",") if v.strip().strip("'\"")]
        elif val == "":
            data[key] = None
        else:
            data[key] = val.strip("'\"")
    return data, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("vault")
    ap.add_argument("--type-key", default="type")
    ap.add_argument("--area-key", default="area")
    ap.add_argument("--templates", default="Templates")
    ap.add_argument("--raw-dirs", default="Inbox,Archive")
    ap.add_argument("--resources", default="Resources",
                    help="folder of knowledge that fits no area; its notes may leave area empty")
    ap.add_argument("--allowed-root", default="Start.md,Tasks.md")
    ap.add_argument("--extra", default="CLAUDE.md,.claude",
                    help="agent files to scan for placeholders, relative to --project")
    ap.add_argument("--project", default=None,
                    help="project folder (default: the vault itself if it holds CLAUDE.md, else its parent)")
    ap.add_argument("--area-types", default="knowledge,project,map",
                    help="type values that must carry the area property")
    a = ap.parse_args()
    vault = a.vault
    if not os.path.isdir(vault):
        print(f"error: not a folder: {vault}", file=sys.stderr)
        sys.exit(2)  # a typo in the path must not read as a clean vault
    files = list(walk(vault))
    if not any(f.endswith(".md") for f in files):
        print(f"error: no notes in {vault}: wrong folder?", file=sys.stderr)
        sys.exit(2)
    by_name = {}
    for p in files:
        base = p.rsplit("/", 1)[-1].lower()
        by_name.setdefault(base, []).append(p)
        if base.endswith(".md"):
            by_name.setdefault(base[:-3], []).append(p)

    heading_cache = {}

    def headings(p):
        if p not in heading_cache:
            text = read(vault, p, strict=False)
            heading_cache[p] = {norm_heading(h) for h in re.findall(r"^#{1,6}\s+(.+?)\s*#*\s*$", text, re.M)}
        return heading_cache[p]

    errors, warnings = [], []
    area_types = set(a.area_types.split(","))
    raw_dirs = tuple(d.strip() + "/" for d in a.raw_dirs.split(",") if d.strip())
    allowed_root = {x.strip() for x in a.allowed_root.split(",") if x.strip()} | {"CLAUDE.md", "AGENTS.md"}

    tpl_ok = re.compile(r"\{\{(?:date|time)[^}]*\}\}|\{\{(?:title|AREA)\}\}")

    def placeholders(rel, text, in_tpl, note=True):
        text = re.sub(r"%%.*?%%", "", text, flags=re.S)
        if note:  # code in a note is the owner's content (Vue, Jinja, QuickAdd...), not a leftover
            text = re.sub(r"```.*?```", "", text, flags=re.S)
            text = re.sub(r"`[^`\n]*`", "", text)
        for m in re.finditer(r"\{\{[^{}\n]{1,80}\}\}", text):
            if not (in_tpl and tpl_ok.fullmatch(m.group(0))):
                errors.append(f"PLACEHOLDER {rel}: {m.group(0)}")

    vault_abs = os.path.abspath(vault)
    project = a.project or (vault_abs if os.path.isfile(os.path.join(vault_abs, "CLAUDE.md"))
                            else os.path.dirname(vault_abs))
    third_party = set()
    lock = os.path.join(project, "skills-lock.json")
    if os.path.isfile(lock):
        with open(lock, encoding="utf-8") as fh:
            third_party = set((json.load(fh).get("skills") or {}).keys())
    for extra in [x.strip() for x in a.extra.split(",") if x.strip()]:
        ep = os.path.join(project, extra)
        if os.path.isfile(ep):
            paths = [ep]
        else:
            paths = []
            for r, ds, fs in os.walk(ep):
                rel_parts = os.path.relpath(r, ep).replace(os.sep, "/").split("/")
                if "skills" in rel_parts and rel_parts[-1] in third_party:
                    ds[:] = []
                    continue
                paths += [os.path.join(r, f) for f in fs if f.endswith((".md", ".json"))]
        for fp in paths:
            if os.path.basename(fp) == "settings.local.json":
                continue
            with open(fp, encoding="utf-8", errors="replace") as fh:
                placeholders(os.path.relpath(fp, project).replace(os.sep, "/"), fh.read(), False, note=False)

    for p in files:
        if p in ("CLAUDE.md", "AGENTS.md"):
            continue  # agent files at the vault root: scanned as --extra, not notes
        if not p.endswith(".md"):
            continue
        is_drawing = p.endswith(".excalidraw.md")
        try:
            text = read(vault, p)
        except NotUtf8 as e:
            errors.append(f"ENCODING {p}: {e}")
            continue
        if not is_drawing:
            placeholders(p, text, p.startswith(a.templates + "/"))
        fm_block, body = split_frontmatter(text)
        in_templates = p.startswith(a.templates + "/")
        if "/" not in p and p not in allowed_root and not is_drawing:
            warnings.append(f"LOOSE    {p}")
        if not is_drawing:
            fm = {}
            if fm_block is not None:
                fm, err = parse_frontmatter(fm_block)
                if err:
                    errors.append(f"YAML     {p}: {err}")
            if not in_templates and not p.startswith(raw_dirs):
                t = fm.get(a.type_key)
                if not t:
                    errors.append(f"NO-TYPE  {p}")
                elif t in area_types and not fm.get(a.area_key) and not p.startswith(a.resources + "/"):
                    errors.append(f"NO-AREA  {p} ({a.type_key}: {t})")
            for blk in re.findall(r"```base\r?\n(.*?)```", body, re.S):
                if yaml:
                    try:
                        yaml.safe_load(blk)
                    except Exception as e:  # noqa: BLE001
                        errors.append(f"BASE     {p}: {str(e).splitlines()[0]}")
        if is_drawing or in_templates:
            continue  # templates hold placeholder links; drawings are checked by excalidraw.py
        scan = re.sub(r"```.*?```", "", body, flags=re.S)
        scan = re.sub(r"`[^`\n]*`", "", scan)
        scan = re.sub(r"%%.*?%%", "", scan, flags=re.S)
        for m in LINK.finditer(scan):
            target, head = m.group(1).strip(), m.group(2)
            if target:
                key = target.split("/")[-1].lower()
                cands = by_name.get(key) or by_name.get(key + ".md")
                if not cands:
                    errors.append(f"BROKEN   {p} -> {m.group(0)}")
                    continue
                tp = cands[0]
            else:
                tp = p
            if head and tp.endswith(".md") and not tp.endswith(".excalidraw.md"):
                # [[note#A#B]] is subheading B under A: every part must exist; ^id is a block
                parts = [x.strip() for x in head.split("#") if x.strip()]
                if any(not x.startswith("^") and norm_heading(x) not in headings(tp) for x in parts):
                    errors.append(f"HEADING  {p} -> {m.group(0)}")

    for p in files:
        if p.endswith(".base"):
            if yaml:
                try:
                    yaml.safe_load(read(vault, p, strict=False))
                except Exception as e:  # noqa: BLE001
                    errors.append(f"BASE     {p}: {str(e).splitlines()[0]}")

    for line in errors + warnings:
        print(line)
    if not yaml:
        print("note: PyYAML not installed, Bases syntax not checked (pip install pyyaml)")
    print(json.dumps({"files": len(files), "errors": len(errors), "loose": len(warnings)}))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
