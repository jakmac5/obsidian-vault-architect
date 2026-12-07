# Agent layer

The files that let an agent (Claude Code) run the vault day to day: the owner pastes a link or a thought, the agent triages it into a task, a note, or nothing. Copy them from `assets/agent-layer/` into the project folder (next to the vault in the wrapper layout), translate to the profile's language, and fill every `{{…}}` with the profile's names (the fill-in rules at the top of [BUILD.md](BUILD.md); `<…>` formats stay). `check_vault.py` scans `CLAUDE.md` and `.claude/` for leftovers.

| Asset | Goes to | Role |
|---|---|---|
| `CLAUDE.md` | project root | vault rules, placed above the existing Vault profile section; when the owner already has a `CLAUDE.md`, merge rule by rule and keep theirs where they conflict |
| `skills/capture/SKILL.md` | `.claude/skills/capture/` | triage of any incoming material (model-invoked: fires on links, pasted text, "save…") |
| `skills/review/SKILL.md` | `.claude/skills/review/` | weekly review (user-invoked) |
| `agents/extractor.md` | `.claude/agents/` | reads one source, returns a triage card; cheap model, read-only |
| `agents/verifier.md` | `.claude/agents/` | checks a note it did not write against its source; read-only |
| `settings.json` | `.claude/settings.json` | lets the agent read the project, edit only the vault, and commit |

Rename the skills to words the owner uses (e.g. Polish `zapisz` / `przeglad`): the name is what they type. Keep the capture skill's description listing the material it fires on.

## Phone capture (when the profile says phone)
Claude Code's remote control lets the owner send material from the Claude mobile app to a session running on their computer: a one-line launcher in the project folder, e.g. `claude remote-control --name "<Vault name>" --permission-mode acceptEdits`, started on the computer (which must stay on). Material then arrives in the capture skill like any message. When the owner uses a separate config directory (`CLAUDE_CONFIG_DIR`), the launcher sets it before calling `claude`.

## Gotchas
- Skills and subagents are loaded at session start; after copying them, the owner starts a new session (or you read the files directly in this one).
- Companion skills installed globally land in `~/.claude/skills`; a session running with another `CLAUDE_CONFIG_DIR` does not see them. Project-level installs (`.claude/skills/` in the project folder) work in every profile.
