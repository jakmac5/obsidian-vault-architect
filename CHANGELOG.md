# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [0.1.1] - 2026-12-08

### Fixed
- `check_vault.py` heading links match the way Obsidian matches them: case and punctuation are ignored (`## Step 1: Install` is linked as `[[note#Step 1 Install]]`), every part of `[[note#A#B]]` must exist, and block references (`[[note#^id]]`) are not reported as missing headings.
- `check_vault.py` reads `[[note\|alias]]` inside tables, keeps the frontmatter of a note with a byte order mark, and reports a note that is not UTF-8 as `ENCODING` instead of crashing.
- `check_vault.py` and `excalidraw.py check` exit with 2 when the vault folder does not exist (and `check_vault.py` when it holds no notes), so a wrong path no longer reads as a clean vault.
- `word_setup.py`: a plugin counts as installed only with both `main.js` and `manifest.json`, and downloads land in a temporary folder first, so an interrupted download is retried on the next run. `--plugin` values are validated before anything is written (exit 2), every id in Obsidian's community list is accepted, and `--plugin ID=owner/repo` now also replaces the repo of a default plugin that is not installed yet.

### Added
- `SECURITY.md`: how to report a vulnerability, and what the skills and scripts write, install and download.
- Tests for `excalidraw.py convert`, `word_setup.py apply` (offline, including an interrupted download), `check_vault.py --project/--extra` and non-ASCII file names in `loss_check.py`.

## [0.1.0] - 2026-12-07

First public release.

### Added
- `obsidian-vault-architect` skill: an interview that fills the vault profile, then a **build** branch (empty folder) or an **audit** branch (existing vault: snapshot, inferred profile, plan, approval, loss check).
- The vault model: triage into task, knowledge or delete; one task list; notes routed into area maps and Bases by `type` and `area`; claim-titled knowledge notes; one writer.
- Drafts in the Inbox: new notes default to `Inbox/`, the core Unique note creator makes `YYYY-MM-DD HHmm` drafts from the `Draft` template, and `in_progress: true` keeps the agent off a draft still being written.
- Summary note at the end of every run: what changed and why, how to use it, and proposed updates to agent instruction files (`CLAUDE.md`, `AGENTS.md`, …) that mention the vault.
- Agent layer assets: `CLAUDE.md`, capture and weekly review skills, read-only extractor and verifier subagents.
- Scripts (Python 3.9+, stdlib only): `check_vault.py` (links, headings, YAML, routing properties, placeholders; Resources notes may leave `area` empty), `loss_check.py` (exit 2 when it cannot run, so a git error never reads as "0 lost"), `excalidraw.py`.
- `obsidian-vault-architect-word` skill: the same vault for owners used to Word, in plain words, with `word_setup.py` (Live Preview, Editing Toolbar, ribbon, Templates) and a How to use note.
- Claude Code plugin marketplace manifest, tests, and CI on Linux, Windows and macOS (Python 3.9 and 3.14, Bases syntax checked with PyYAML), including the official Agent Skills validator.
- `examples/demo-vault`: a vault built from the assets with fictional data, checked in CI; screenshot in `docs/`.
- Frontmatter strictly per the Agent Skills spec; the descriptions limit use to explicit requests.
- `vault.css`: dashboard card grid and area callouts that keep their colours in the default theme and in themes that read RGB triplets.

[0.1.1]: https://github.com/jakmac5/obsidian-vault-architect/releases/tag/v0.1.1
[0.1.0]: https://github.com/jakmac5/obsidian-vault-architect/releases/tag/v0.1.0
