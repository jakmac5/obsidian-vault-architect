# Audit branch: repairing an existing vault

The owner's notes are the asset. You restructure around them; every fact that was in the vault before is still in the vault after, and you can prove it.

## 1. Snapshot
Before the first write: with git, commit the current state of the project folder as `snapshot before restructuring` (`git add -A` there, so the owner's uncommitted work is safe too; note the hash). Without git, ask to `git init` (recommended) or copy the vault to a sibling folder `<vault>-before-<date>`. Ask the owner to close Obsidian, or at least not edit, while you work.

Done when the snapshot hash or copy path is in your notes for step 6.

## 2. Infer the profile
Read the folder tree, the frontmatter keys and values in use (count them), templates, `.obsidian/` (`appearance.json`, `community-plugins.json`, `core-plugins.json`, `templates.json`), and any `CLAUDE.md` / `AGENTS.md`. Fill the profile from what exists: the owner's own key names and language win over the model's English defaults. Then confirm it with the owner ([INTERVIEW.md](INTERVIEW.md)), asking only the fields the vault could not answer, and write it down as INTERVIEW.md says.

## 3. Audit
Dispatch read-only subagents, each with the profile and one job:
- **Structure critic**: apply every rule below to every note; return findings as `rule | file | problem | proposed fix`.
- **Duplicate hunter**: the same fact, list or instruction stated in more than one note; return each with its locations and which one should become the single source.
- **Context scan** (only if the owner named project folders): as in [BUILD.md](BUILD.md#2-context-scan-only-when-the-owner-named-folders).

Also run `check_vault.py` and `excalidraw.py check` yourself. The rules, each traced to [MODEL.md](MODEL.md):

| Rule | Check |
|---|---|
| R1 routing | every note outside the Inbox and Archive has `type`; knowledge, project and map notes have `area` with values equal to area folder names |
| R2 one task list | next steps live only in the task list; project notes embed their section; checkboxes elsewhere are checklists (procedure, test plan, skills), not next steps |
| R3 next step | every active project has at least one open task; every task is verb + object |
| R4 claims | knowledge notes: "When it's useful", source, confidence; a claim title for single-thought notes (topic collections keep their titles); never propose a rename for wording alone |
| R5 links | every link resolves, including `#heading` targets |
| R6 YAML | frontmatter parses; Windows paths single-quoted |
| R7 placement | no loose notes in the vault root; raw material in the Inbox; finished projects in the Archive |
| R8 maps | each area has a map whose lists come from `base` blocks; hand lists only for the few most important notes |
| R9 duplication | each fact, list or rule has one home; other places link to it |
| R10 templates | one template per type in use, with allowed values in its `%% %%` comment |
| R11 dashboard | Start shows tasks, Inbox, areas, active projects, recent knowledge |
| R12 drawings | drawings pass `excalidraw.py check`, follow the style, and link to notes |
| R13 drafts | new notes default to the Inbox (`app.json` `newFileLocation`, `newFileFolderPath`); Unique note creator on, into the Inbox, `YYYY-MM-DD HHmm`, `Draft` template (`zk-prefixer.json`); the `Draft` template exists |

Findings covered by the profile's Exceptions line are dropped. Done when every rule has been applied to every note and each finding has a proposed fix or a question for the owner.

## 4. Plan and approval
Show the owner the plan grouped by kind: properties added, notes moved, notes merged (which into which), new templates / maps / views, drawings, and anything you propose to archive. Moves, merges and renames need an explicit yes; property additions and new views can go under one approval. A property value only the owner knows (an area, a confidence level, a next step) is a question in the plan, never a guess. Rules the owner waives go on the profile's Exceptions line. What leaves the structure goes to the Archive.

## 5. Apply
Order: properties and templates → moves and merges → task list consolidation → area maps and Bases → Start and snippet → agent layer → drawings. New material from `assets/` follows the fill-in rules at the top of [BUILD.md](BUILD.md) and its steps 3–7; existing notes keep their wording. A rename or move rewrites every `[[link]]` to the note in the same commit (edits made outside Obsidian do not update links). Edit with exact-match replacements (a script asserting each old string occurs once, or your edit tool) rather than regenerating whole notes, so untouched text stays byte-identical. Commit after each group with what and why.

Regenerating a drawing changes nothing visible but rewrites its file; restore drawings you did not mean to change from git.

## 6. Verify
1. `loss_check.py <vault> <snapshot>`: every lost URL, code span or number is restored, or named in the report as a deliberate removal.
2. `check_vault.py` and `excalidraw.py check`: zero errors (loose-root warnings only where the owner chose to keep them). What they skipped (Bases syntax without PyYAML, compressed drawings) goes in the report as **not verified**, never as clean.
3. A reviewer subagent that made none of the changes checks the result against the rules above and the approved plan, and returns `file | problem | fix` plus what it could not check. Fix what holds up.
4. Facts in new or rewritten knowledge notes that came from outside the vault go to a verifier subagent with their sources; unconfirmed ones get **(unverified)** and `to_verify: true`.
5. Final commit.

Done when the loss check is clean or fully explained, both checks pass, and reviewer and verifier findings are fixed or answered.
