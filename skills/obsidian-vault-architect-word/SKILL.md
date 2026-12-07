---
name: obsidian-vault-architect-word
description: obsidian-vault-architect for non-technical owners used to Word. Builds or repairs the same vault, sets Obsidian up to feel like Word (Live Preview, Editing Toolbar, ribbon, Templates) and talks in plain words. Use only when the user explicitly asks for it, for a vault owner who knows Word but not Markdown, YAML or git.
license: MIT
compatibility: Built for Claude Code. Needs the obsidian-vault-architect skill installed next to it, Python 3.9+ (stdlib only) and network access to download the Editing Toolbar plugin from GitHub.
metadata:
  version: "0.1.0"
  repository: https://github.com/jakmac5/obsidian-vault-architect
---

# Obsidian vault architect, Word edition

Same job as `obsidian-vault-architect` (the **base** skill): build or repair a triage-driven vault. The difference is the owner, a **Word user**: someone at home in Word who has never met Markdown, YAML, git or a terminal. You do every technical part yourself; the owner answers questions about their work and clicks through a few first-open steps.

`<skill>` is this skill's folder, `<base>` the base skill's folder, a sibling: `<skill>/../obsidian-vault-architect/`.

## Plain words
Every message to the owner uses their words, never the tool's. Translate as you talk:

| You think | You say |
|---|---|
| vault | your notes folder |
| properties, frontmatter | the fields at the top of a note |
| template | ready-made note form |
| Base, view | table that fills itself |
| commit, git | saved version you can go back to |
| plugin | add-on |
| Live Preview | normal editing view |
| ribbon | narrow bar of buttons on the left |
| Markdown syntax | the toolbar button that does it |

Paths, commands, hashes, file formats and script output stay in your own notes. The owner sees outcomes and decisions: what exists, what changed, what they need to decide or click.

## 1. Load the base
Read `<base>/SKILL.md` in full. When `<base>` is missing, ask once, then install it at project level from the project folder with `npx skills add jakmac5/obsidian-vault-architect -a claude-code -s obsidian-vault-architect -y`.

Done when the base `SKILL.md` is read.

## 2. Run the base steps 1–6, with these changes
Follow the base skill step by step. Where this file and a base file disagree, this file wins.

**Base step 2 (companions).** One plain question covers them all ("I'll add a few tools that help me write your notes correctly, okay?"). Excalidraw is the "drawing add-on"; with a yes you install it yourself in step 4 (`--plugin obsidian-excalidraw-plugin`), so the owner's manual step disappears.

**Base step 3 (profile).** Ask only about the owner's work; set the technical fields yourself and name them once in the confirmation:
- Ask, in plain words: areas (3), projects or folders you may look through (4), recurring record kinds with examples such as clients or job applications (5), where new material comes from (6), whether Claude should sort pasted material for them (7), drawings yes/no and a colour (8).
- Default without asking: language = the one the owner writes in (1), wrapper layout (2), git yes, explained as "every change is a saved version, nothing gets lost" (9), current theme and the Start dashboard (10).
- Add the profile line `- Word setup: yes (Live Preview, Editing Toolbar, ribbon, Templates, How to use note)` and add `How to use.md` (in the profile's language) to the Check line's `--allowed-root`.
- Confirm with a plain summary: areas, projects, record kinds, what Claude will do. The raw profile block goes into `CLAUDE.md` unshown.

**Base step 4 (branch).**
- Build branch: right after BUILD step 1 (scaffold), do the **Word setup** below. In BUILD step 6, link the How to use note from Start's "How to add" callout.
- Audit branch: the Word setup is one line in the AUDIT step 4 plan ("I'll make Obsidian look and work more like Word") and runs with the "Start and snippet" group of step 5. Settings the owner already chose differently (another view mode, a hidden ribbon button) are listed in the plan and kept unless they say yes.
- Verify (BUILD step 8 / AUDIT step 6): add `python <skill>/scripts/word_setup.py check <vault>`, zero `FAIL`.

**Base step 5 (summary note).** Same note, in plain words (the table above):
- "What changed" and "How to use it" name no paths, commands, property keys or file formats: "every note now has its topic filled in", not "added `area` to 42 notes".
- "How to use it" links the How to use note and adds only what this run made new.
- Proposed updates quote the instruction text exactly, since that is what gets changed, but say first in plain words what the change does ("Claude's instructions in your *Offers* folder still point to the old notes folder"). The owner only answers yes or no; you apply it.

**Base step 6 (report).** Plain words, short, and click-by-click for the first open (each step one line, the owner's language, the exact button names of their Obsidian language):
1. Open Obsidian → "Open folder as vault" → the notes folder.
2. When Obsidian asks whether to trust the folder's author, pick "Trust author and enable plugins". If it does not ask: Settings → Community plugins → "Turn on community plugins".
3. Check that the toolbar with bold, colours and headings sits above the note, and the button bar on the left.
4. Open the How to use note.
5. Open the summary note: on the Start page, top of the Inbox list.
Then what was checked (in outcomes: "all links work, nothing got lost"), decisions you took for them, and open questions. Paths and commands only when the owner asks.

## Word setup
Do it with Obsidian closed: Obsidian rewrites its settings files on exit and would undo yours. Ask the owner to close it, then run

```
python <skill>/scripts/word_setup.py apply <vault> [--plugin obsidian-excalidraw-plugin]
```

It sets, keeping every other setting:
- **Live Preview by default**: `app.json` `livePreview: true`, `defaultViewMode: "source"` (Obsidian's name for editing mode); tabs saved in Source mode in `workspace.json` reopen in Live Preview.
- **Editing Toolbar**: downloads the community plugin `editing-toolbar` (Word-like bar: bold, colours, headings, lists; default position top) into `.obsidian/plugins/` and lists it in `community-plugins.json`.
- **Ribbon**: `appearance.json` `showRibbon: true`; the Quick switcher, Graph view, Templates, Command palette, Canvas and Bases buttons are un-hidden in `workspace.json`.
- **Templates**: core plugins Templates, Quick switcher, Graph and Command palette on; Templates folder and the `YYYY-MM-DD` date format in `templates.json` (the folder comes from the base `templates.json`; the script reports it when missing).

When a download fails (no network, GitHub refused), the script prints `FAIL` for each plugin it could not get: run `apply` again once the network is back. If it keeps failing, the click-by-click list gets the manual route: Settings → Community plugins → Browse → search the plugin's name ("Editing Toolbar") → Install → Enable.

Then write the **How to use** note from `<skill>/assets/How to use.md` into the vault root, translated, with the profile's names filled in (the base fill-in rules at the top of `<base>/references/BUILD.md`).

Done when `word_setup.py check <vault>` prints no `FAIL` and the How to use note exists; its `MANUAL` lines go into the report's first-open steps.
