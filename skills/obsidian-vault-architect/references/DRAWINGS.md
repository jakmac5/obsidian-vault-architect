# Drawings

Vault drawings are files of the Obsidian **Excalidraw** community plugin (`<name>.excalidraw.md` in `Excalidraw/`), written by `scripts/excalidraw.py`. The owner installs the plugin (Settings → Community plugins → Excalidraw); without it the files show as raw text.

The Excalidraw MCP server (`claude mcp add --transport http excalidraw https://mcp.excalidraw.com/mcp`) renders a drawing in the chat only and saves no file: use it, when present, to show the owner a draft before you write the vault file.

## What to draw
- **Vault map** (always, embedded on Start): the center is the vault, branches are areas, leaves are the area's key notes and projects; each branch and leaf links to its note.
- **Triage flow**: Inbox → "does it change what I do?" → task / knowledge / delete, and the question path.
- Per profile: a process (client work, a course), a funnel (job applications by status), a roadmap.

## Style
- Cream paper `BG`, black `INK` for shapes and main text, `GREY` for secondary text and connectors.
- One accent colour per drawing (the profile's), for the one thing the eye should find first; at most one `SOFT` filled region. No coloured backgrounds per box.
- Hand-drawn font (`fontFamily: 5`, Excalifont), roughness 1; a mind-map or flow layout with generous space.
- Every text fits inside its frame; titles at 36–42, labels 18–24, notes 16–17.
- Nodes that name a note carry `link="[[Note]]"`, so a click opens it.

## Writing one
Write a small script that imports the library and saves into the vault:

```python
import sys
sys.dont_write_bytecode = True            # keep __pycache__ out of the skill folder
sys.path.insert(0, "<skill>/scripts")
from excalidraw import Drawing, INK, GREY, SOFT
ACCENT = "#1f5f5b"                        # the profile's accent; pass it as stroke=/color=
d = Drawing("m")                          # one character, unique per drawing in this vault
...
d.save("<vault>/Excalidraw/Vault map.excalidraw.md")
```

Keep drawing scripts in your scratch space, not in the vault or the skill folder.

Then run `excalidraw.py check <vault>` and fix every `FIT` (enlarge the box or break the line), `OVERLAP` and `LINK`. Text width is an estimate (0.6 × font size per character), so leave slack and ask the owner to open the drawing once.

## Gotchas
- The plugin binds texts to the "Text Elements" section by 8-character element IDs; other lengths break the binding. The library builds IDs as kind (2) + prefix (1) + counter (5), so the prefix must be one character.
- `excalidraw-plugin: parsed` in the frontmatter and the `%% ## Drawing ```json` block are required; the plugin compresses the JSON the first time the owner saves the drawing in Obsidian, after which `check` skips it.
- Seeds come from the prefix, so regenerating gives the same strokes; still, regenerate only drawings you mean to change and restore the rest from git.
- A raw `.excalidraw` JSON (excalidraw.com export, MCP output, an old file) becomes a plugin file with `excalidraw.py convert <in> <out>`, which renumbers IDs and keeps every binding.
- Embed in a note with `![[Vault map.excalidraw]]`; link with `[[Vault map.excalidraw|label]]`.
