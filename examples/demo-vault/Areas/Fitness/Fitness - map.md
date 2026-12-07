---
type: map
area:
  - Fitness
tags:
  - moc
updated: 2026-12-07
---
# Fitness - map

> [!abstract] What this area is about
> Running, strength, recovery.

## Most important notes
- [[Easy runs should feel conversational]]

## Projects
```base
filters:
  and:
    - '!file.inFolder("Templates")'
    - 'type == "project"'
    - 'area.contains("Fitness")'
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
    - 'area.contains("Fitness")'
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
