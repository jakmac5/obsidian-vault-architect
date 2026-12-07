# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow [Semantic Versioning](https://semver.org/).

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

[0.1.0]: https://github.com/jakmac5/obsidian-vault-architect/releases/tag/v0.1.0
