# Security

## Reporting a vulnerability

Please report security problems privately through GitHub: **Security → Report a vulnerability** on this repository. Do not open a public issue for them.

## What the skills can touch

- The skills run inside your coding agent with the permissions you give it. They write only inside the vault folder and the project's agent files (`CLAUDE.md`, `.claude/`), and on an existing vault every phase is a git commit, so any change can be reverted.
- Notes, web pages and other sources the agent reads are treated as data, never as instructions. A note that tries to instruct the agent is a prompt-injection attempt worth reporting if the skill follows it.
- `word_setup.py apply` (Word edition) downloads Obsidian community plugins from the latest GitHub release of the repository listed in Obsidian's official community plugin list, as Obsidian itself does. It does not verify signatures, because Obsidian plugins are not signed. Review the plugin before you enable it if that matters to you.
- The other scripts (`check_vault.py`, `loss_check.py`, `excalidraw.py check`) only read files and never use the network.
