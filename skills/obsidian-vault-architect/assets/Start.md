---
type: start
cssclasses:
  - dashboard
tags:
  - moc
updated: "{{today}}"
---
# Start

> [!quote] Every piece of information ends as a **task**, a **knowledge note**, or **deleted**.

> [!cards]
> > [!todo] [[Tasks]]
> > The only list of next steps. Due dates on top.
>
> > [!question] Inbox
> > Captures waiting for triage. List below the cards.
>
> > [!abstract] [[Projects.base|Projects]]
> > Active projects, status board, by kind.
>
> > [!example] [[Knowledge.base|Knowledge]]
> > All notes, "To verify" filter.

## Inbox
```base
filters:
  and:
    - 'file.inFolder("Inbox")'
    - 'file.ext == "md"'
views:
  - type: list
    name: Inbox
    order:
      - file.name
      - waiting
```

## Areas

> [!cards]
> > [!{{area-id}}] [[{{Area}} - map|{{Area}}]]
> > {{one line: what lives here}}
>
> > [!{{area-id}}] [[{{Area}} - map|{{Area}}]]
> > {{one line}}

## Active projects
![[Projects.base#Active]]

## Vault map
![[Vault map.excalidraw]]

## Recently changed knowledge
![[Knowledge.base#Recently changed]]

> [!info]- How to add
> - **From the computer:** open the agent in the project folder and paste a link or a thought; it triages it (capture skill).
> - **From the phone:** {{the phone channel from the profile, or delete this line}}
> - **In Obsidian:** a new note (`Ctrl+N`, or *Unique note creator* on the phone) lands in the Inbox as a draft; tick `{{in_progress}}` while still writing. The capture skill files it.
> - **Once a week:** the review skill.
> - **How information flows:** [[Triage flow.excalidraw|triage flow]].
> - **Templates** (`Templates/`): {{template list}}. Insert: command palette → "Templates: Insert template".
