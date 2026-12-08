# Contributing

Issues and pull requests are welcome. For anything larger than a fix, open an issue first so we can agree on the change to the vault model.

## Writing rules for the skills

- **English, imperative, short.** The agent reads every word; a rule without a reason gets broken. Give the reason in the same sentence.
- **The model is the source of truth.** A new rule goes into `references/MODEL.md` with its reason, then into the steps that apply it (`BUILD.md`, `AUDIT.md`, the audit rules table) and, if it affects daily use, the agent-layer assets.
- **Progressive disclosure.** `SKILL.md` stays a short entry point (under 500 lines and 20 KB); details live in `references/`, one level deep.
- **Assets are English templates.** `{{…}}` is a fill-in the agent replaces from the profile; `<…>` is a format left for the owner. Document every new fill-in in the rules at the top of `references/BUILD.md`; `check_vault.py` reports any that survive in a vault.
- **Scripts:** Python 3.9+, standard library only, UTF-8 output, read-only unless the script's name says otherwise (`word_setup.py apply`). Exit code 1 means problems found; 2 means the check could not run (wrong path or arguments), so it never reads as a pass.
- **Frontmatter:** only [Agent Skills spec](https://agentskills.io/specification) fields (`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`). Tool-specific fields such as Claude Code's `disable-model-invocation` fail the official validator, so the description carries "Use only when the user explicitly asks…" instead.
- **Examples are fictional.** No real people, companies, clients or personal vault content in templates, references, tests or `examples/`.

## Checks

```bash
python -m unittest discover -s tests -v
```

Official spec validator (Python 3.11+): `pip install skills-ref`, then `agentskills validate skills/obsidian-vault-architect` and the same for the Word edition.

To check the plugin manifest with Claude Code installed: `claude plugin validate .`

After changing assets, rebuild or hand-edit `examples/demo-vault` so it still passes `check_vault.py` (the tests run it).

## Releasing

1. Bump the version in `.claude-plugin/marketplace.json` (twice), in the `metadata.version` of both `SKILL.md` files, and add a section to `CHANGELOG.md`. The tests fail if they disagree.
2. Commit, tag `vX.Y.Z`, push the tag, and create a GitHub release from the changelog section.
