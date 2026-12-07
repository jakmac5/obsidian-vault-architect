---
name: review
description: Weekly review of the knowledge base - Inbox, tasks, projects, use of notes.
disable-model-invocation: true
---

# Weekly review

Goal: knowledge and tasks reach a decision or a piece of work. End with a short report; every vault change goes in one commit `review: YYYY-MM-DD`.

1. **Inbox.** Process `{{vault}}/{{Inbox}}/` with the `capture` skill. List `{{waiting}}: owner` items with their question.
2. **Tasks.** In `{{vault}}/{{Tasks}}.md`: move tasks checked more than a week ago to `{{vault}}/{{Archive}}/{{Tasks}} - done.md`. List tasks past their due date and tasks older than 30 days without one (to decide: do / schedule / delete).
3. **Projects.** For each note in `{{vault}}/{{Projects}}/` with `status: active`: does it have at least one open task in `{{Tasks}}.md`? List projects without a next step. List `waiting` projects waiting longer than 14 days with a question about a reminder. Move `status: done` projects to `{{vault}}/{{Archive}}/` and remove their empty section from `{{Tasks}}.md`.
4. **Use of knowledge.** Notes changed in the last 7 days (`git log --since=7.days --name-only -- {{vault}}`): for each, propose one place to use it (a project, a decision, a text).
{{one step per optional type, e.g.: Job applications sent more than 14 days ago: list for a decision (follow up / mark rejected).}}

Report (≤ 20 lines): Inbox questions, tasks to decide, projects without a step, proposed uses of notes.
