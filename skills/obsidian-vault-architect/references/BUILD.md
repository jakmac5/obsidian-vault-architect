# Build branch: a new vault

Starting point: an empty or missing folder and a confirmed profile. Every name you write comes from the profile. Assets are in English, so when the vault language is not English, translate headings, callout text, keys and values while copying. Every `{{…}}` in an asset is a fill-in: replace it with the profile's value (`{{today}}` and Templates-style `{{date:YYYY-MM-DD}}` / `{{title}}` in real notes become the date and the note name). Text in `<…>` is a format the owner or agent fills later and stays. Inside the vault's Templates folder only `{{date…}}`, `{{time…}}`, `{{title}}` and the area map's `{{AREA}}` stay; `check_vault.py` reports every other leftover as PLACEHOLDER.

## 1. Scaffold
- Create the project folder; with git in the profile, `git init` there and copy `assets/gitignore` to `<project>/.gitignore`.
- Create the layout folders from [MODEL.md](MODEL.md#layout) inside the vault, with the profile's names; empty ones get a `.gitkeep`.
- Copy `assets/obsidian/*.json` into `<vault>/.obsidian/` (core plugins incl. Bases, Templates and Unique note creator; Templates folder; new notes land in the Inbox and unique notes there too, named `YYYY-MM-DD HHmm`, from the `Draft` template; the `vault` CSS snippet enabled). On a vault Obsidian has never opened this is safe; Obsidian fills in the rest on first open.
- Write `<project>/CLAUDE.md` holding the confirmed **Vault profile** section (step 7 adds the rules above it when the profile has the agent layer).

Done when the tree matches the layout and the first commit (`scaffold`) exists.

## 2. Context scan (only when the owner named folders)
Dispatch read-only subagents, one per group of folders. Brief each one: read README, CLAUDE.md / AGENTS.md, package.json, docs/, notes/; skip node_modules and builds; return per project the goal in one sentence, stack, repo URL, status signals (last commit date, TODOs), the next obvious step, and the folder path; copy no personal data (phone numbers, addresses, credentials).

Done when every named folder has a summary or a stated reason it could not be read.

## 3. Templates
Copy from `assets/templates/`: `Note`, `Project`, `Area map`, `Draft` always; each optional type from the profile (`Job application`, `Client`, `Training`, `Learner checklist`). In each: fill the area placeholder (`{{company area}}`, `{{job-hunt area}}`, `{{teaching area}}`) with the profile's area, the `%% %%` comment with the allowed values, and `Note`'s comment with the area names. A learner checklist's `{{part N}}` headings and `skill_N` keys become the course's parts.

## 4. Projects, clients and tasks
- One note per project from the `Project` template. Facts come from the interview and the step 2 scan only: unknown fields stay empty; a goal you had to word yourself ends with "(to confirm)". Empty sections stay as headings.
- With the `client` type: one client note per client the projects name, in `<company area>/Clients/`; the project's `client` property holds `"[[<Client>]]"`.
- `Tasks.md` from `assets/Tasks.md`: one `## <project>` section per project note, ordered by priority, plus `## No project`. Seed each section with the next step the owner or the scan gave.

## 5. Areas
Per area: folder, `<Area> - map.md` from the `Area map` template with `{{AREA}}` filled in (frontmatter, heading, both `base` blocks). Each optional type gets one more `base` block on the map of its area, filtered by its `type`: clients as a table (status, priority), job applications as a kanban grouped by `status`, learners as a table of their level properties, trainings as a table sorted by date.

## 6. Views and dashboard
- `Bases/Projects.base`, `Bases/Knowledge.base` from `assets/bases/`, with keys, values and folder names mapped: every `file.inFolder("…")` (Templates, Inbox, Resources) in the Bases, the area maps and Start uses the profile's folder name.
- `Start.md` from `assets/Start.md`: one card per area (callout id and one-line description from the profile); drop the phone line when the profile has no phone capture.
- `.obsidian/snippets/vault.css` from `assets/snippets/vault.css`: replace the sample area line with one line per area (callout id, RGB, Lucide icon).
- The status board is a Bases kanban view, which needs a recent Obsidian (1.14 or later); if the owner's version shows nothing there, switch that view to a table grouped by `status`.

Use the `obsidian-bases` and `obsidian-markdown` skills for any syntax beyond the assets.

## 7. Agent layer and drawings
Per the profile: [AGENT-LAYER.md](AGENT-LAYER.md), then [DRAWINGS.md](DRAWINGS.md): at least the vault map (embedded on Start) and the triage flow (linked from Start's "How to add").

## 8. Verify and commit
1. `python <skill>/scripts/check_vault.py <vault>` with the profile's arguments: zero errors. It checks Bases syntax only when PyYAML is importable; if it prints the PyYAML note, run `pip install pyyaml` (with the owner's okay) or review every `base` block against the `obsidian-bases` skill by hand.
2. `python <skill>/scripts/excalidraw.py check <vault>`: zero problems.
3. A reviewer subagent that wrote none of it reads `CLAUDE.md`, Start, Tasks, every map, the templates and Bases, and returns problems as `file | problem | fix` (max 15 lines), plus what it could not check. Fix what holds up.
4. With the `obsidian-cli` skill and Obsidian's CLI enabled, open Start and one map and look; otherwise tell the owner which pages to open first.
5. Commit everything in the project folder (`git add -A`): `vault: built from profile (<areas>)`.

Done when both checks pass, reviewer findings are fixed or answered, and the commit exists.
