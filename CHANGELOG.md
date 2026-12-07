# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Fixed
- `check_vault.py`: block references (`[[note#^id]]`) are no longer reported as missing headings; heading links are compared ignoring case, as Obsidian does, and `[[note#A#B]]` checks subheading B; a note with a byte order mark keeps its frontmatter; a note that is not UTF-8 is reported as `ENCODING` instead of crashing the check.
- `check_vault.py` and `excalidraw.py check` exit with 2 when the vault folder does not exist, so a typo in the path no longer reads as a clean vault.
- `word_setup.py`: a plugin counts as installed only with both `main.js` and `manifest.json`, and downloads land in a temporary folder first, so an interrupted download is retried on the next run; plugin ids and repos are validated before they reach a path or URL.
- Asset placeholders `{{today}}` in frontmatter are quoted, as in the templates.

### Added
- `SECURITY.md`; tests for `excalidraw.py convert`, `word_setup.py apply` (offline), `check_vault.py --project/--extra` and non-ASCII file names in `loss_check.py`.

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

[Unreleased]: https://github.com/jakmac5/obsidian-vault-architect/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/jakmac5/obsidian-vault-architect/releases/tag/v0.1.0
