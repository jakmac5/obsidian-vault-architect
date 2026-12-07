---
type: map
area:
  - {{AREA}}
tags:
  - moc
updated: "{{date:YYYY-MM-DD}}"
---
# {{AREA}} - map

> [!abstract] What this area is about
> 

## Most important notes
- [[ ]]

## Projects
```base
filters:
  and:
    - '!file.inFolder("Templates")'
    - 'type == "project"'
    - 'area.contains("{{AREA}}")'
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
    - 'area.contains("{{AREA}}")'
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

%% Replace every {{AREA}} with the area name (exactly as in the notes' area property). Filename: "<Area> - map". %%
