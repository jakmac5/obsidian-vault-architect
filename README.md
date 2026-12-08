# obsidian-vault-architect

[![CI](https://github.com/jakmac5/obsidian-vault-architect/actions/workflows/ci.yml/badge.svg)](https://github.com/jakmac5/obsidian-vault-architect/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-6b4fbb.svg)](https://agentskills.io)

Agent skills that build a new [Obsidian](https://obsidian.md) vault, or repair an existing one, into a **triage-driven second brain**, and leave behind an agent layer that keeps it that way.

![Animated overview: interview, vault profile, build or audit, verify, summary note; then the Start dashboard cards and the plugin install command](docs/hero.gif)

- Every piece of information ends as a **task**, a **knowledge note**, or **deleted**.
- **One task list**, with each project note embedding its own section.
- Notes are routed by two properties (`type`, `area`) into **area maps** and **Bases** views, so nothing is listed by hand.
- A **Start dashboard**, **Excalidraw drawings** in a calm hand-drawn style, and an Inbox where your **drafts** wait for the agent to file them.

The skill interviews you first and writes everything in **your language**, with your folder and property names. On an existing vault it snapshots first, asks before moving anything, and proves with a loss check that no URL, code span or number disappeared.

## Skills

| Skill | Use when |
|---|---|
| [`obsidian-vault-architect`](skills/obsidian-vault-architect/SKILL.md) | You want to set up, restructure or audit an Obsidian vault. |
| [`obsidian-vault-architect-word`](skills/obsidian-vault-architect-word/SKILL.md) | The vault's owner knows Word but not Markdown, YAML or git. Same vault, plain words, and Obsidian set up to feel like Word (Live Preview, Editing Toolbar, ribbon, Templates). |

Their descriptions tell the agent to start them only when you explicitly ask for a vault build or audit, never because you mention Obsidian or edit a note. For a hard guarantee in Claude Code, add `disable-model-invocation: true` to the frontmatter of your installed copy; the published skills leave it out because the [Agent Skills spec](https://agentskills.io/specification) validator rejects non-spec fields.

## How it works

```mermaid
flowchart LR
    A[Interview] --> P[Vault profile<br/>names, areas, language]
    P --> B{Folder}
    B -- empty --> Build[Build:<br/>scaffold, templates,<br/>maps, Bases, Start]
    B -- existing vault --> Audit[Audit:<br/>snapshot, 13 rules,<br/>plan, your approval]
    Build --> V[Verify:<br/>checker, loss check,<br/>reviewer subagent]
    Audit --> V
    V --> S[Summary note<br/>in your Inbox]
```

1. **Interview.** Language, areas of your life and work, current projects (or folders it may scan), record types such as job applications or clients, how material reaches you (desktop, phone), drawings, git. On an existing vault it infers all of this first and only asks you to confirm.
2. **Build or audit.** An empty folder gets the full layout. An existing vault gets a snapshot commit, a findings list against the [vault model](skills/obsidian-vault-architect/references/MODEL.md), and a plan grouped by kind. Moves, merges and renames wait for your explicit yes.
3. **Verify.** `check_vault.py` (links, headings, YAML, routing properties, leftover placeholders), `loss_check.py` on the audit branch, `excalidraw.py check`, and a reviewer subagent that made none of the changes.
4. **Summary note.** A short note in your Inbox: what changed and why, how to use it day to day, and proposed edits to your `CLAUDE.md` / `AGENTS.md` and other agent instructions that mention the vault. Nothing outside the vault is changed without your yes.

Day to day, the optional **agent layer** takes over: you paste a link, a thought or a phone capture, and the capture skill triages it into a task, a note or nothing. A weekly review skill empties the Inbox and checks that every active project has a next step.

![Animated triage: each Inbox item becomes a task in Tasks.md, a knowledge note listed on its area map, or is deleted, until the Inbox is empty](docs/triage.gif)

## The vault it builds

```text
<project>/
├── CLAUDE.md            agent rules + your vault profile
├── .claude/             capture and review skills, extractor and verifier subagents
└── vault/
    ├── Start.md         dashboard
    ├── Tasks.md         the one task list
    ├── Inbox/           raw captures and your drafts, waiting for triage
    ├── Projects/        one note per project, embedding its task section
    ├── Areas/<Area>/    knowledge, each area with "<Area> - map.md"
    ├── Resources/       knowledge that fits no area
    ├── Archive/
    ├── Templates/       one per note type, plus Draft
    ├── Bases/           Projects.base, Knowledge.base
    └── Excalidraw/      vault map, triage flow
```

Folder names, property keys and values come from your profile, e.g. `Zadania.md`, `Obszary/`, `typ`, `obszar` in a Polish vault.

**See it first:** [`examples/demo-vault`](examples/demo-vault) is a small vault built from the skill's assets with a fictional profile (areas Web, Cooking, Fitness). Open the folder in Obsidian ("Open folder as vault") to click through Start, the maps, Bases and an Inbox draft. CI runs the checker on it, so it always matches the model.

![Start dashboard of the demo vault: cards for Tasks, Inbox, Projects and Knowledge, the Inbox list, area cards and the active projects table](docs/start-dashboard.png)

## Install

### Claude Code plugin (recommended)

```bash
claude plugin marketplace add jakmac5/obsidian-vault-architect
claude plugin install obsidian-vault-architect@obsidian-vault-architect
```

Or inside a session: `/plugin marketplace add jakmac5/obsidian-vault-architect`, then `/plugin install obsidian-vault-architect@obsidian-vault-architect`. Plugin skills are namespaced: run `/obsidian-vault-architect:obsidian-vault-architect` (or `…:obsidian-vault-architect-word`).

### skills CLI (Claude Code, Codex, Cursor and other agents)

```bash
npx skills add jakmac5/obsidian-vault-architect -a claude-code -s obsidian-vault-architect obsidian-vault-architect-word
```

The Word edition reads the base skill's files, so install both.

### Manual

Copy both folders from `skills/` into `~/.claude/skills/` (all projects) or `<project>/.claude/skills/` (one project).

## Usage

Open Claude Code in the folder that holds, or will hold, your vault. If you installed the plugin, run:

```text
/obsidian-vault-architect:obsidian-vault-architect
```

If you installed with the skills CLI or copied the folders by hand, run:

```text
/obsidian-vault-architect
```

Use the `obsidian-vault-architect-word` skill instead for an owner who knows Word and wants plain words and a Word-like editor.

The skill offers to install its companions, the official [obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills) (`obsidian-markdown`, `obsidian-bases`, optional `obsidian-cli`). For drawings, install the *Excalidraw* community plugin in Obsidian. When it finishes, open the summary note at the top of the Inbox list on Start.

## Safety

- Your content is moved or archived, never deleted.
- On an existing vault the first write is a snapshot commit (without git: `git init` or a copy of the vault next to it); every phase after it is its own commit. Nothing is pushed.
- Everything the skills write, install or download is listed in [SECURITY.md](SECURITY.md), which also says how to report a vulnerability.
- Only the main agent writes; subagents read and summarise. Web pages and note contents are treated as data, never as instructions.
- Settings files are written with Obsidian closed, since Obsidian rewrites them on exit.

## Requirements

- [Claude Code](https://claude.com/claude-code) (the skills use subagents and slash commands; other agents can follow them with less automation).
- Obsidian 1.9 or later for Bases.
- Python 3.9+ for the scripts, standard library only. With PyYAML installed, `check_vault.py` also checks Bases syntax.
- git (recommended): snapshots, history, and the loss check.

## Repository layout

| Path | What |
|---|---|
| `skills/obsidian-vault-architect/` | `SKILL.md`, `references/` (model, interview, build, audit, drawings, agent layer), `assets/` (templates, Bases, Start, CSS snippet, Obsidian settings, agent layer), `scripts/` |
| `skills/obsidian-vault-architect-word/` | Word edition: `SKILL.md`, `word_setup.py`, How to use note |
| `.claude-plugin/marketplace.json` | Claude Code plugin marketplace |
| `examples/demo-vault/` | a vault built by the skill, fictional data |
| `docs/` | README screenshot and animations |
| `tests/` | skill spec and packaging checks, script smoke tests, demo vault check |

## Development

```bash
python -m unittest discover -s tests -v
```

CI runs the same suite on Linux, Windows and macOS, plus the official Agent Skills validator (`pip install skills-ref`, then `agentskills validate skills/<name>`). See [CONTRIBUTING.md](CONTRIBUTING.md) for the writing rules and the release steps.

## License

[MIT](LICENSE)
