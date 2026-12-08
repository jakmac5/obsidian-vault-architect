#!/usr/bin/env python3
"""Make an Obsidian vault feel like Word. Stdlib only.

Usage:
  python word_setup.py apply <vault_dir> [--plugin ID[=owner/repo] ...] [--force]
  python word_setup.py check <vault_dir> [--plugin ID ...]

apply (run with Obsidian closed; it refuses while Obsidian runs unless --force):
  app.json            livePreview: true, defaultViewMode: "source" (editing mode)
  appearance.json     showRibbon: true
  core-plugins.json   templates, switcher, graph, command-palette on
  templates.json      dateFormat YYYY-MM-DD (folder is left as set; reported if missing)
  workspace.json      un-hides the ribbon buttons of switcher, graph, templates,
                      command-palette, canvas, bases; markdown tabs saved in Source
                      mode reopen in Live Preview (only when the file exists)
  plugins             downloads editing-toolbar (plus each --plugin) from
                      the latest GitHub release into .obsidian/plugins/<id>/ and lists
                      it in community-plugins.json; an installed plugin is kept as is.
                      The repo comes from Obsidian's community list, or from
                      ID=owner/repo for a plugin that is not listed there

check prints one line per item: OK, FAIL (exit code 1) or MANUAL (cannot be
verified from files; tell the owner what to click).
Exit code 2: wrong usage (no such folder, a malformed --plugin) or Obsidian is running;
nothing has been written then.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request

sys.stdout.reconfigure(encoding="utf-8")

# id -> GitHub repo; None = look it up in Obsidian's community list.
PLUGINS = {"editing-toolbar": None}
CORE_ON = ["templates", "switcher", "graph", "command-palette"]
RIBBON_SHOWN = ["switcher", "graph", "templates", "command-palette", "canvas", "bases"]
REGISTRY = "https://raw.githubusercontent.com/obsidianmd/obsidian-releases/master/community-plugins.json"
RELEASE = "https://github.com/{repo}/releases/latest/download/{name}"
# Every id in Obsidian's community list fits (some use capitals or "_"); no dots or
# slashes, so the id cannot leave .obsidian/plugins/. Used with fullmatch.
PLUGIN_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
REPO = re.compile(r"[A-Za-z0-9_-][A-Za-z0-9_.-]*/[A-Za-z0-9_-][A-Za-z0-9_.-]*")
NEEDED = ("main.js", "manifest.json")  # a plugin counts as installed only when both are there


def load(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        text = f.read().strip()
    return json.loads(text) if text else default


def save(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def obsidian_running():
    try:
        if sys.platform == "win32":
            out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq Obsidian.exe", "/NH"],
                                 capture_output=True).stdout  # bytes: tasklist prints in the OEM codepage
            return b"obsidian.exe" in out.lower()
        return subprocess.run(["pgrep", "-xi", "obsidian"], capture_output=True).returncode == 0
    except OSError:
        return False


def core_enabled(core, plugin_id):
    if isinstance(core, list):
        return plugin_id in core
    return core.get(plugin_id) is True


def markdown_leaves(node):
    if isinstance(node, dict):
        state = node.get("state")
        if node.get("type") == "leaf" and isinstance(state, dict) and state.get("type") == "markdown":
            yield state.setdefault("state", {})
        for value in node.values():
            yield from markdown_leaves(value)
    elif isinstance(node, list):
        for value in node:
            yield from markdown_leaves(value)


def hidden_ribbon(workspace):
    items = workspace.get("left-ribbon", {}).get("hiddenItems", {})
    # keys are "<plugin id>:<localised label>"
    return [k for k, hidden in items.items() if hidden and k.split(":", 1)[0] in RIBBON_SHOWN]


def usage_error(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(2)


def parse_plugins(extra):
    plugins = dict(PLUGINS)
    for item in extra:
        pid, _, repo = item.partition("=")
        if not PLUGIN_ID.fullmatch(pid):
            usage_error(f"not a plugin id: {pid!r} (letters, digits, '-' and '_')")
        if repo and not REPO.fullmatch(repo):
            usage_error(f"not a GitHub repo: {repo!r} (owner/repo)")
        if repo or pid not in plugins:  # ID=owner/repo replaces the repo from the list
            plugins[pid] = repo or None
    return plugins


def installed(cfg, plugin_id):
    return all(os.path.isfile(os.path.join(cfg, "plugins", plugin_id, n)) for n in NEEDED)


def download_plugin(cfg, plugin_id, repo, registry_cache):
    target = os.path.join(cfg, "plugins", plugin_id)
    if installed(cfg, plugin_id):
        return f"kept     {plugin_id} (already installed)"
    if not repo:
        if not registry_cache:
            with urllib.request.urlopen(REGISTRY, timeout=30) as r:
                registry_cache.extend(json.load(r))
        entry = next((p for p in registry_cache if p["id"] == plugin_id), None)
        if not entry:
            raise RuntimeError(f"{plugin_id} is not in the community plugin list; pass {plugin_id}=owner/repo")
        repo = entry["repo"]
        if not REPO.fullmatch(repo):
            raise RuntimeError(f"unexpected repo in the community list: {repo!r}")
    # Download everything first, copy after: a download that fails halfway must not leave
    # a half-installed plugin that the next run would keep as "already installed".
    with tempfile.TemporaryDirectory() as tmp:
        got = []
        for name, required in (("main.js", True), ("manifest.json", True), ("styles.css", False)):
            url = RELEASE.format(repo=repo, name=name)
            try:
                with urllib.request.urlopen(url, timeout=60) as r:
                    data = r.read()
            except Exception:
                if required:
                    raise
                continue
            with open(os.path.join(tmp, name), "wb") as f:
                f.write(data)
            got.append(name)
        os.makedirs(target, exist_ok=True)
        for name in got:
            shutil.copyfile(os.path.join(tmp, name), os.path.join(target, name))
    return f"installed {plugin_id} from {repo}"


def apply(vault, plugins, force):
    cfg = os.path.join(vault, ".obsidian")
    if obsidian_running() and not force:
        print("STOP     Obsidian is running; ask the owner to close it, then run again.")
        return 2
    os.makedirs(cfg, exist_ok=True)

    app = load(os.path.join(cfg, "app.json"), {})
    app.update(livePreview=True, defaultViewMode="source")
    save(os.path.join(cfg, "app.json"), app)

    appearance = load(os.path.join(cfg, "appearance.json"), {})
    appearance["showRibbon"] = True
    save(os.path.join(cfg, "appearance.json"), appearance)

    core_path = os.path.join(cfg, "core-plugins.json")
    core = load(core_path, {})
    for pid in CORE_ON:
        if isinstance(core, list):
            if pid not in core:
                core.append(pid)
        else:
            core[pid] = True
    save(core_path, core)

    tpl_path = os.path.join(cfg, "templates.json")
    tpl = load(tpl_path, {})
    tpl.setdefault("dateFormat", "YYYY-MM-DD")
    save(tpl_path, tpl)

    ws_path = os.path.join(cfg, "workspace.json")
    if os.path.exists(ws_path):
        ws = load(ws_path, {})
        items = ws.get("left-ribbon", {}).get("hiddenItems", {})
        for key in hidden_ribbon(ws):
            items[key] = False
        for state in markdown_leaves(ws):
            if state.get("source") is True or state.get("mode") == "source":
                state["mode"] = "source"
                state["source"] = False
        save(ws_path, ws)

    community_path = os.path.join(cfg, "community-plugins.json")
    community = load(community_path, [])
    registry = []
    status = 0
    for pid, repo in plugins.items():
        try:
            print(download_plugin(cfg, pid, repo, registry))
            if pid not in community:
                community.append(pid)
        except Exception as e:  # network, GitHub, missing release
            print(f"FAIL     {pid} not downloaded ({e})")
            status = 1
    save(community_path, community)
    print("applied  Live Preview, ribbon, core plugins, templates date format")
    return status


def check(vault, plugins):
    cfg = os.path.join(vault, ".obsidian")
    lines = []

    def report(ok, text):
        lines.append(("OK      " if ok else "FAIL    ") + text)

    app = load(os.path.join(cfg, "app.json"), {})
    report(app.get("livePreview", True) is True and app.get("defaultViewMode", "source") == "source",
           "Live Preview is the default editing mode (app.json)")
    report(load(os.path.join(cfg, "appearance.json"), {}).get("showRibbon", True) is True,
           "ribbon is shown (appearance.json)")
    core = load(os.path.join(cfg, "core-plugins.json"), {})
    for pid in CORE_ON:
        report(core_enabled(core, pid), f"core plugin {pid} is on")
    tpl = load(os.path.join(cfg, "templates.json"), {})
    folder = tpl.get("folder", "")
    report(bool(folder) and "{{" not in folder and os.path.isdir(os.path.join(vault, folder)),
           f"Templates folder is set and exists ({folder or 'not set'})")
    ws_path = os.path.join(cfg, "workspace.json")
    if os.path.exists(ws_path):
        ws = load(ws_path, {})
        hidden = hidden_ribbon(ws)
        report(not hidden, "ribbon buttons visible" + (f" (hidden: {', '.join(hidden)})" if hidden else ""))
        report(not any(s.get("source") is True for s in markdown_leaves(ws)), "no tab reopens in Source mode")
    community = load(os.path.join(cfg, "community-plugins.json"), [])
    for pid in plugins:
        report(installed(cfg, pid) and pid in community, f"plugin {pid} installed and enabled")
    lines.append("MANUAL  owner trusts the vault author / turns on community plugins on first open")
    lines.append("MANUAL  owner sees the toolbar above the note and the button bar on the left")
    print("\n".join(lines))
    return 1 if any(line.startswith("FAIL") for line in lines) else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["apply", "check"])
    ap.add_argument("vault")
    ap.add_argument("--plugin", action="append", default=[], help="extra plugin: its id, or id=owner/repo when not in Obsidian's community list")
    ap.add_argument("--force", action="store_true", help="apply even while Obsidian runs")
    a = ap.parse_args()
    if not os.path.isdir(a.vault):
        usage_error(f"not a folder: {a.vault}")
    plugins = parse_plugins(a.plugin)  # before apply writes anything: a typo must not leave half a setup
    sys.exit(apply(a.vault, plugins, a.force) if a.command == "apply" else check(a.vault, plugins))


if __name__ == "__main__":
    main()
