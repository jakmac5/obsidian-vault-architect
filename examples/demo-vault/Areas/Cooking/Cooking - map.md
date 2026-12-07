---
type: map
area:
  - Cooking
tags:
  - moc
updated: 2026-12-07
---
# Cooking - map

> [!abstract] What this area is about
> Bread, techniques, recipes worth repeating.

## Most important notes
- [[A starter peaks four to eight hours after feeding]]

## Projects
```base
filters:
  and:
    - '!file.inFolder("Templates")'
    - 'type == "project"'
    - 'area.contains("Cooking")'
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
    - 'area.contains("Cooking")'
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
