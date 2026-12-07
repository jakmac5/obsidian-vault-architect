# Interview and vault profile

The interview fills the **profile**: every name, area and option the vault will use. Speak the owner's language. Ask only what you cannot look up: in the audit branch, infer each field from the vault first (folder names, frontmatter keys, templates, `.obsidian/` config) and ask the owner to confirm or correct the inferred profile in one message.

## How to ask

- Closed choices (yes/no, pick one) go through your question tool (`AskUserQuestion` in Claude Code) in batches of up to four; put the recommended option first.
- Open answers (areas, projects, folders to scan) go in one plain chat message with numbered questions; the owner answers them in one reply.
- Two rounds is the norm: open questions first, then closed ones shaped by the answers. A third round only for contradictions.

## Fields

| # | Field | Ask | Default when the owner skips |
|---|---|---|---|
| 1 | language | language of notes, folders and property keys | the language the owner writes in |
| 2 | location | vault path; wrapper (`<project>/vault/`) or vault at project root | wrapper, for a new vault |
| 3 | areas | lasting areas of life and work (3–8), one line each on what goes there | none: always ask |
| 4 | projects | current projects, or folders you may scan for them (README, CLAUDE.md, package.json; read-only) | an empty `Projects/` |
| 5 | optional types | recurring record kinds: job applications, clients, trainings / learners, other | none |
| 6 | capture | where material comes from: desktop chat, phone, email forwarding | desktop chat |
| 7 | agent layer | CLAUDE.md + capture and weekly review skills + subagents | yes |
| 8 | drawings | vault map and flows in Excalidraw; accent colour | yes, accent `#1f5f5b` |
| 9 | git | local repo with a commit per change (no remote) | yes |
| 10 | look | keep the current theme, or name one; dashboard on Start | keep theme, dashboard yes |

Each area also gets a callout id (lowercase, no spaces), an RGB colour and a Lucide icon name for the dashboard. When the vault's CSS snippet already defines them, take those; otherwise propose them and the owner corrects.

## The profile

Write it as a `## Vault profile` section appended to `<project>/CLAUDE.md`, the file in the project folder next to `.claude/` (in a vault without a wrapper, the vault root). Append; never rewrite the owner's existing rules there. Until the file exists, keep the profile in your reply. It is the single place every later step and every future session reads names from:

```markdown
## Vault profile
- Language: Polish
- Vault: `vault/` inside the project folder
- Folders: Inbox → `Inbox`, Tasks.md → `Zadania.md`, Projects → `Projekty`, Areas → `Obszary`, Resources → `Zasoby`, Archive → `Archiwum`, Templates → `Szablony`, Bases → `Bazy`
- Keys: type → `typ`, area → `obszar`, kind → `rodzaj`, priority → `priorytet`, source → `zrodlo`, confidence → `pewnosc`, to_verify → `do_sprawdzenia`, waiting → `czeka`, in_progress → `w_toku`
- Values: knowledge → `wiedza`, project → `projekt`, map → `mapa`; status: idea → `pomysł`, active → `aktywny`, waiting → `czeka`, paused → `wstrzymany`, done → `zakończony`; kind: … ; confidence: … ; waiting on owner → `czeka: użytkownik`
- Names: Tasks section "No project" → `Bez projektu`; Bases → `Projekty.base`, `Wiedza.base`; Start → `Start.md`; Draft template → `Szkic`; summary note → `Zmiany w bazie YYYY-MM-DD`
- Areas: Ogród (`ogrod`, 46,160,67, `sprout`): warzywa, kompost · Bieganie (`bieganie`, 230,126,34, `footprints`): plany treningowe, regeneracja · …
- Projects: remont-kuchni (area Dom, waiting, priority 1, next: zamówić wycenę blatu) · … (or: scanned from `<folders>`)
- Optional types: client
- Agent layer: yes · capture: desktop + phone · drawings: yes, accent `#1f5f5b` · git: yes
- Exceptions: the Ogród area has no map yet (two notes) · …
- Check: `python <absolute path of this skill>/scripts/check_vault.py vault --type-key typ --area-key obszar --templates Szablony --raw-dirs Inbox,Archiwum --resources Zasoby --allowed-root Start.md,Zadania.md --area-types wiedza,projekt,mapa`
```

The Check line is built from the lines above it (vault folder, keys, Templates, Inbox, Archive and Resources names, root files, type values); rebuild it whenever one of them changes.

Done when every field has a value (answered or defaulted and said so), the owner has confirmed the profile, and it is written down.
