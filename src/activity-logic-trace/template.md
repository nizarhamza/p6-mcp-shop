Logic trace of activity {task_code} in project {project}: the activity, its predecessors and successors, the predecessors that drive its early dates and what starts each driving chain, the successors that set its late dates up to the source, and where its total float comes from. Read only: nothing is written to the database.

This skill gives you every figure: you copy fields, you never compute them.
- reference/spec.json: the calls, the slots (each a field of one call) and the tables.
- reference/fields.md: for every slot and table column, its field, unit, format and meaning.
- reference/report.md: the report to fill.
- reference/checks.md: stop rules and checks to run before answering.
- reference/example.md: the report filled on a demo project (an example of the format, not of the figures).

Calls, in this order. Each call is one page: the report shows that page and says when there are more,
so do not read further pages.
[steps]

[rules]

[word]

For this skill:
- A link drives when its gap is 0 on the dates of the last F9: copy the driving rows and the late gaps as
  returned, never work out a gap from two dates.
- The chain to the source shows the first successor that controls each activity (the first item of its
  controlled_by list); when an activity has several, the others are left out of the table.
- Propose and make no change: to change the logic, the user edits it in P6 (or asks for a relationship
  edit, which is a dry run first and is applied only after the user's explicit yes), then reschedules (F9).
