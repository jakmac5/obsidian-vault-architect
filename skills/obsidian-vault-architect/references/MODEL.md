# The vault model

The target both branches build toward. Every rule here has a reason; when the owner wants an exception, keep the reason in view and record it on the profile's **Exceptions** line, so later audits respect it. Names below are the English defaults: the **profile** (see [INTERVIEW.md](INTERVIEW.md)) maps each folder, property key and value to the owner's language, and the vault uses only the mapped names.

## Principles

1. **Triage.** Every piece of information ends in exactly one place: an **action** (a task), **knowledge** (a note), or **deleted**. Delete is the default; keep only what changes what the owner will do or serves a named project or area. Hoarding "just in case" makes an archive nobody opens. When context is missing, the item waits in the Inbox with a question instead of a guess.
   - **Drafts start in the Inbox.** Every note the owner starts in Obsidian lands in `Inbox/` (the default folder for new notes); on the phone the core *Unique note creator* makes a `YYYY-MM-DD HHmm` note from the `Draft` template in one tap, with no title to invent. The owner writes freely and never picks a folder or properties: capture turns each draft into a task or a correct note and removes it from the Inbox. A draft still being written carries `in_progress: true`, and capture skips it.
2. **One task list.** `Tasks.md` holds every next step, one `## <project>` section per project note, plus `## No project`. A task is a physical next step: verb + object ("email X about Y", never "Y matter"). Project notes show their section with an embed `![[Tasks#<project>]]`, so tasks exist once.
   - A **checklist** is not a task list: a procedure, a test plan or a learner's skills stay as checkboxes in their own note; the task list holds the one step that uses it ("go through the checklist in [[X]]").
   - Tasks with a due date surface through a core-search `query` block (`task-todo:"📅"`), no plugin needed.
3. **Properties route notes.** `type` and `area` decide where a note appears: area maps and Bases filter on them; nothing is listed by hand. A note without them is invisible. A note can belong to several areas (`area` is a list), so files never need moving to "fit".
4. **Claims, not topics.** A knowledge note holds one thought, titled as a one-sentence claim in the owner's words, with a "When it's useful" callout, its source, and a confidence value. Exception: a collection on one subject (tips, a setup, a reference like "Windows pitfalls") keeps a topic title and grows in place. Renaming an existing note is never cosmetic: it needs the owner's yes and a rewrite of every link to it.
5. **Filename = title.** Links are `[[name]]` only, and every link resolves to an existing file. Area and project lists come from the folders, never from memory.
6. **One writer.** Only the main agent thread writes to the vault and the task list. Subagents read sources in parallel and return short summaries; a separate agent that did not write a note verifies it against its source.
7. **History.** The vault lives in a local git repo; every change is a commit saying what and why.

## Layout

| Path | Holds |
|---|---|
| `Inbox/` | raw captures and the owner's drafts awaiting triage (principle 1); an item waiting on the owner carries `waiting: owner` and its question, a draft still being written `in_progress: true` |
| `Tasks.md` | the one task list (principle 2) |
| `Projects/` | one note per project, embedding its task section |
| `Areas/<Area>/` | knowledge of each lasting area, subfolders by topic; each area has `<Area> - map.md` |
| `Resources/` | knowledge that fits no area |
| `Archive/` | finished projects, outdated notes, moved-out material |
| `Templates/` | one template per note type, plus `Draft` for the Inbox (core plugins Templates and Unique note creator point here) |
| `Bases/` | `Projects.base`, `Knowledge.base` |
| `Excalidraw/` | `.excalidraw.md` drawings |
| `Start.md` | dashboard |

Recommended wrapper: a project folder holding `CLAUDE.md`, `.claude/` and `vault/`, so agent files stay out of the vault's graph and search. A vault already at the project root works too.

## Schema

| type | Lives in | Properties (besides `type`, `area`, `tags`, `updated`) |
|---|---|---|
| `knowledge` | `Areas/…`, `Resources/` | `source`, `confidence` (`verified at source` · `from practice` · `inferred` · `unverified`), `to_verify: true` when something is unconfirmed |
| `project` | `Projects/` | `kind` (`company` · `client` · `own` · `personal` …), `status` (`idea` · `active` · `waiting` · `paused` · `done`), `priority` (1 high … 3 low), `client`, `stack`, `repo`, `url`, `folder` |
| `map` | `Areas/<Area>/` | — |
| `start`, `tasks` | vault root | — |
| optional, from the profile | a subfolder of its area, e.g. `<Company>/Clients/` | e.g. `application` (job hunt), `client` (freelance), `training`, `learner`: own status vocabulary, listed in the template's `%% %%` comment; its area map gets a `base` block for it |

- `area` values equal the area folder names exactly (`Home Garden`, not `home-garden`). Knowledge in `Resources/` fits no area by definition, so its `area` may stay empty.
- `updated: YYYY-MM-DD` on every note, shown in maps and views (the "recently changed" view sorts by file modification time, which needs no upkeep).
- Windows paths in YAML go in single quotes (`'C:\Users\…'`): inside double quotes a backslash starts an escape and breaks the frontmatter.
- Allowed values live in a `%% … %%` comment at the bottom of each template, the single place to change them.

## Notes, maps and views

- **Templates**: copy from `assets/templates/`; a template's only job is the right properties plus the skeleton the principles need (claim title, "When it's useful", source, confidence; project goal callout + task embed). `Draft` is the exception: only `in_progress: false` and a one-line hint, since capture fills in the rest.
- **Area map** `<Area> - map.md` (`type: map`): one-paragraph abstract callout, a short hand-picked "most important" list, then `base` blocks listing the area's projects and knowledge by property. The hand list stays short; the Bases carry completeness.
- **Bases**: `Projects.base` (active table, status kanban, by kind) and `Knowledge.base` (recently changed, all by folder, "to verify", resources). Every view filtered by `type` also excludes the Templates folder (`!file.inFolder("Templates")`), since templates carry a `type` too.
- **Start** dashboard: a principle quote, cards for Tasks / Inbox / Projects / Knowledge, the Inbox as a list Base, area cards, active projects, the vault map drawing, recently changed knowledge, and a collapsed "how to add" callout. Cards are nested callouts inside `> [!cards]`, laid out as a grid by `assets/snippets/vault.css`; each area gets its own callout type with a colour and a Lucide icon in that snippet.

## Drawings

Draw what a reader navigates or decides with (the vault map, the triage flow, a process, a funnel), never decoration. Style: cream paper, black and grey ink, one accent colour, hand-drawn font, text inside its frame, and nodes linked to the notes they name. Mechanics and gotchas: [DRAWINGS.md](DRAWINGS.md).

## Agent layer (optional, from the profile)

`CLAUDE.md` with the vault's rules, a capture skill that triages, a weekly review skill, read-only `extractor` and `verifier` subagents. Details: [AGENT-LAYER.md](AGENT-LAYER.md).
