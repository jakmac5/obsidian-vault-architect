---
type: map
area:
  - Web
tags:
  - moc
updated: 2026-12-07
---
# Web - map

> [!abstract] What this area is about
> Front-end craft, performance, accessibility.

## Most important notes
- [[Small images make the largest paint faster]]

## Projects
```base
filters:
  and:
    - '!file.inFolder("Templates")'
    - 'type == "project"'
    - 'area.contains("Web")'
views:
  - type: table
    name: Projects
    order:
      - file.name
      - status
      - kind
      - client
    sort:
      - property: priority
        direction: ASC
```

## All knowledge in this area
```base
filters:
  and:
    - '!file.inFolder("Templates")'
    - 'type == "knowledge"'
    - 'area.contains("Web")'
views:
  - type: table
    name: Knowledge
    order:
      - file.name
      - file.folder
      - updated
    sort:
      - property: updated
        direction: DESC
```
