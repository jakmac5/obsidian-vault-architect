#!/usr/bin/env python3
"""Excalidraw drawings for an Obsidian vault, in the vault's hand-drawn style. Stdlib only.

Library (import from a drawing script placed next to this file or on sys.path):
    from excalidraw import Drawing, INK, GREY, ACCENT, SOFT
    d = Drawing("a")                      # one character, unique per drawing in the vault
    title = d.text(60, 30, "My vault", 42)
    hub = d.box(500, 300, 260, 110, "Projects", 24, link="[[Projects map]]")
    leaf = d.box(900, 300, 220, 80, "Tasks", 20)
    d.arrow(766, 355, 894, 340, start=hub, end=leaf)
    d.save("vault/Excalidraw/Vault map.excalidraw.md")

CLI:
    python excalidraw.py check <vault_dir>          # every .excalidraw.md in the vault
    python excalidraw.py convert <in.excalidraw> <out.excalidraw.md>
        Turns a raw Excalidraw JSON (e.g. exported from excalidraw.com or the MCP)
        into the Obsidian plugin format: 8-character IDs and a Text Elements section.

`check` reports: IDs not 8 characters or duplicated, links to missing notes, free texts
that overlap, and bound texts that do not fit their container (estimated width).
Exit codes: 0 clean, 1 problems found, 2 wrong usage or the vault folder does not exist.
"""
import json
import os
import random
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

INK = "#1e1e1e"      # main ink
GREY = "#5c5f66"     # secondary text, connectors
ACCENT = "#1f5f5b"   # default accent; a drawing script passes the profile's colour as stroke=/color=
SOFT = "#efe6d8"     # barely-there fill for one emphasised region
BG = "#fdf8f3"       # cream paper
CHAR_W = 0.60        # Excalifont average glyph width / font size (estimate)
LINE_H = 1.25
PAD = 12             # minimum inner padding of a container around its text

HEADER = [
    "---", "", "excalidraw-plugin: parsed", "tags: [excalidraw]", "", "---",
    "==⚠  Switch to EXCALIDRAW VIEW in the MORE OPTIONS menu of this document. ⚠== "
    "You can decompress Drawing data with the command palette: 'Decompress current Excalidraw file'. "
    "For more info check in plugin settings under 'Saving'",
    "", "", "# Excalidraw Data", "", "## Text Elements",
]


def measure(text, size):
    lines = text.split("\n")
    return max(len(line) for line in lines) * size * CHAR_W, len(lines) * size * LINE_H


class Drawing:
    def __init__(self, prefix):
        if len(prefix) != 1:
            raise ValueError("prefix must be exactly one character: IDs are kind(2) + prefix(1) + counter(5)")
        self.prefix, self.n, self.els, self.texts = prefix, 0, [], []
        self.rnd = random.Random(prefix)  # stable seeds: regenerating gives the same strokes

    def _id(self, kind):
        self.n += 1
        return f"{kind}{self.prefix}{self.n:05d}"

    def _base(self, kind, typ, x, y, w, h, stroke=INK, bg="transparent", sw=2, style="solid", roundness=None,
              link=None):
        e = {
            "id": self._id(kind), "type": typ, "x": x, "y": y, "width": w, "height": h, "angle": 0,
            "strokeColor": stroke, "backgroundColor": bg, "fillStyle": "solid", "strokeWidth": sw,
            "strokeStyle": style, "roughness": 1, "opacity": 100, "groupIds": [], "frameId": None,
            "roundness": roundness, "seed": self.rnd.randint(1, 2**31 - 1), "version": 1,
            "versionNonce": self.rnd.randint(1, 2**31 - 1), "isDeleted": False, "boundElements": [],
            "updated": 1764806400000, "link": link, "locked": False,
        }
        self.els.append(e)
        return e

    def text(self, x, y, text, size=18, color=INK, align="left", container=None, link=None):
        tw, th = measure(text, size)
        if align == "center" and container is None:
            x -= tw / 2
        e = self._base("te", "text", x, y, tw, th, stroke=color, link=link)
        e.update({"text": text, "originalText": text, "fontSize": size, "fontFamily": 5, "textAlign": align,
                  "verticalAlign": "middle" if container else "top", "containerId": container,
                  "autoResize": True, "lineHeight": LINE_H})
        self.texts.append((e["id"], text))
        return e

    def box(self, x, y, w, h, label=None, size=18, stroke=INK, bg="transparent", color=None, sw=2,
            typ="rectangle", style="solid", align="center", link=None):
        """Shape with optional bound label. `link` ("[[Note]]") makes it clickable in Obsidian."""
        kind = {"rectangle": "re", "ellipse": "el", "diamond": "di"}[typ]
        e = self._base(kind, typ, x, y, w, h, stroke=stroke, bg=bg, sw=sw, style=style,
                       roundness={"type": 3 if typ == "rectangle" else 2}, link=link)
        if label:
            tw, th = measure(label, size)
            tx = x + (w - tw) / 2 if align == "center" else x + PAD + 2
            t = self.text(tx, y + (h - th) / 2, label, size, color or INK, align=align, container=e["id"])
            e["boundElements"].append({"type": "text", "id": t["id"]})
        return e

    def arrow(self, x1, y1, x2, y2, start=None, end=None, color=GREY, style="solid", sw=2, mid=None,
              head="arrow", tail=None):
        pts = [[0, 0]] + [[mx - x1, my - y1] for mx, my in (mid or [])] + [[x2 - x1, y2 - y1]]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        e = self._base("ar", "arrow", x1, y1, max(xs) - min(xs), max(ys) - min(ys), stroke=color, sw=sw,
                       style=style, roundness={"type": 2})
        e.update({"points": pts, "lastCommittedPoint": None,
                  "startBinding": {"elementId": start["id"], "focus": 0, "gap": 6} if start else None,
                  "endBinding": {"elementId": end["id"], "focus": 0, "gap": 6} if end else None,
                  "startArrowhead": tail, "endArrowhead": head, "elbowed": False})
        for b in (start, end):
            if b:
                b["boundElements"].append({"type": "arrow", "id": e["id"]})
        return e

    def line(self, x1, y1, x2, y2, color=GREY, style="solid", sw=1.5):
        e = self._base("li", "line", x1, y1, abs(x2 - x1), abs(y2 - y1), stroke=color, sw=sw, style=style,
                       roundness={"type": 2})
        e.update({"points": [[0, 0], [x2 - x1, y2 - y1]], "lastCommittedPoint": None, "startBinding": None,
                  "endBinding": None, "startArrowhead": None, "endArrowhead": None})
        return e

    def save(self, path):
        data = {"type": "excalidraw", "version": 2,
                "source": "https://github.com/zsviczian/obsidian-excalidraw-plugin",
                "elements": self.els,
                "appState": {"gridSize": 20, "viewBackgroundColor": BG, "currentItemFontFamily": 5},
                "files": {}}
        write_plugin_file(path, data, self.texts)


def write_plugin_file(path, data, texts):
    out = list(HEADER)
    for tid, t in texts:
        out += [f"{t} ^{tid}", ""]
    out += ["%%", "## Drawing", "```json", json.dumps(data, ensure_ascii=False, indent="\t"), "```", "%%", ""]
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out))


def convert(src, dst):
    with open(src, encoding="utf-8") as fh:
        d = json.load(fh)
    els = d["elements"]
    m = {e["id"]: f"rm{i:06d}" for i, e in enumerate(els)}
    for e in els:
        e["id"] = m[e["id"]]
        for k in ("containerId", "frameId"):
            if e.get(k):
                e[k] = m.get(e[k], e[k])
        for b in e.get("boundElements") or []:
            b["id"] = m.get(b["id"], b["id"])
        for k in ("startBinding", "endBinding"):
            if e.get(k) and e[k].get("elementId"):
                e[k]["elementId"] = m.get(e[k]["elementId"], e[k]["elementId"])
    d["source"] = "https://github.com/zsviczian/obsidian-excalidraw-plugin"
    texts = [(e["id"], e.get("originalText") or e["text"]) for e in els
             if e["type"] == "text" and not e.get("isDeleted")]
    write_plugin_file(dst, d, texts)
    print(f"elements {len(els)}, texts {len(texts)} -> {dst}")


def check(vault):
    names = set()
    for _root, dirs, files in os.walk(vault):
        dirs[:] = [x for x in dirs if x not in {".obsidian", ".trash", ".git"}]
        for f in files:
            names.add(f.lower())
            if f.lower().endswith(".md"):
                names.add(f.lower()[:-3])
    problems = 0
    for root, dirs, files in os.walk(vault):
        dirs[:] = [x for x in dirs if x not in {".obsidian", ".trash", ".git"}]
        for f in files:
            if not f.endswith(".excalidraw.md"):
                continue
            path = os.path.join(root, f)
            with open(path, encoding="utf-8") as fh:
                s = fh.read()
            m = re.search(r"```json\n(.*)\n```", s, re.S)  # text mode already turned CRLF into \n
            if not m:
                print(f"SKIP     {f}: compressed or hand-made in Obsidian, not checked")
                continue
            els = [e for e in json.loads(m.group(1))["elements"] if not e.get("isDeleted")]
            byid = {e["id"]: e for e in els}
            out = []
            ids = [e["id"] for e in els]
            bad = [i for i in ids if len(i) != 8]
            if bad:
                out.append(f"ID       {len(bad)} ids not 8 characters, e.g. {bad[0]}")
            if len(set(ids)) != len(ids):
                out.append("ID       duplicated ids")
            for e in els:
                link = e.get("link") or ""
                if link.startswith("[["):
                    t = link[2:-2].split("|")[0].split("#")[0].split("/")[-1].lower()
                    if t not in names:
                        out.append(f"LINK     {link}")
            free = [e for e in els if e["type"] == "text" and not e.get("containerId")]
            for i, a in enumerate(free):
                for b in free[i + 1:]:
                    if (a["x"] < b["x"] + b["width"] and b["x"] < a["x"] + a["width"]
                            and a["y"] < b["y"] + b["height"] and b["y"] < a["y"] + a["height"]):
                        out.append(f"OVERLAP  {a['text'][:30]!r} | {b['text'][:30]!r}")
            for e in els:
                c = byid.get(e.get("containerId") or "")
                if e["type"] != "text" or not c:
                    continue
                tw, th = measure(e["text"], e.get("fontSize", 20))
                k = 1.0 if c["type"] == "rectangle" else 0.7  # usable share of an ellipse/diamond
                pad = min(PAD, 0.1 * min(c["width"], c["height"]))
                if tw > c["width"] * k - 2 * pad or th > c["height"] * k - pad:
                    out.append(f"FIT      {e['text'][:30]!r}: text ~{tw:.0f}x{th:.0f}, "
                               f"box {c['width']:.0f}x{c['height']:.0f}")
            for line in out:
                print(f"{f}: {line}")
            if not out:
                print(f"OK       {f} ({len(els)} elements)")
            problems += len(out)
    print(json.dumps({"problems": problems}))
    return problems


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "check":
        if not os.path.isdir(sys.argv[2]):
            print(f"error: not a folder: {sys.argv[2]}", file=sys.stderr)
            sys.exit(2)  # a typo in the path must not read as "0 problems"
        sys.exit(1 if check(sys.argv[2]) else 0)
    if len(sys.argv) == 4 and sys.argv[1] == "convert":
        convert(sys.argv[2], sys.argv[3])
        sys.exit(0)
    print(__doc__)
    sys.exit(2)
