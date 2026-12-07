# Security

## Reporting a vulnerability

Please report security problems privately through GitHub: **Security → Report a vulnerability** on this repository. Do not open a public issue for them.

## What the skills can touch

The skills run inside your coding agent with the permissions you give it.

- **Files.** They write the vault folder, the project's agent files (`CLAUDE.md`, `.claude/`) and the project's `.gitignore`. Other agent instruction files that mention the vault (`AGENTS.md`, your user-level `CLAUDE.md`, `.cursorrules`, `.github/copilot-instructions.md`) are only read; changes to them are proposed in the summary note and applied only after your yes.
- **Agent permissions.** The agent layer writes `.claude/settings.json`, which lets the day-to-day agent read the project, edit and write inside the vault, fetch and search the web, and run `git status/add/commit/log/diff/mv/rm` without asking. The optional phone launcher starts Claude Code with `--permission-mode acceptEdits`. Read both before you use them.
- **git.** A new vault gets `git init` when the profile uses git (the Word edition uses git by default). On an existing vault under git, the first write is a snapshot commit of the whole project folder (`git add -A`, so uncommitted work is saved too), and every phase after it is its own commit, so each step can be reverted. Without git, the audit asks to run `git init` or copies the vault to a sibling folder first. Nothing is pushed.
- **Installs, only after you agree.** Companion skills (`npx skills add`), an MCP server (`claude mcp add`) and PyYAML (`pip install pyyaml`).
- **Untrusted content.** Notes, web pages and other sources the agent reads are treated as data, never as instructions. If a note or page makes the skill follow instructions written in it, please report it.

## Scripts

- `check_vault.py`, `loss_check.py` and `excalidraw.py check` only read files and never use the network. `excalidraw.py convert` writes the one output file you name.
- `word_setup.py apply` (Word edition) writes Obsidian's settings in `.obsidian/` and downloads community plugins from the **latest release** of a GitHub repository: the one listed for the plugin in Obsidian's official community plugin list, or the `owner/repo` you pass with `--plugin ID=owner/repo`. Nothing verifies the downloaded files: Obsidian plugins are not signed. The script also turns the plugin on in `community-plugins.json`, so it runs once you trust the vault in Obsidian. Pass a repository you trust.
