Look-ahead workbook of project {project}: the next {weeks} weeks from the data date written to {path} (grid {grid}), then a short summary of the window, the rows written, the counts per category, the critical activities and the warnings. The P6 database is never written.

This skill gives you every figure: you copy fields, you never compute them.
- reference/spec.json: the calls, the slots (each a field of one call) and the tables.
- reference/fields.md: for every slot and table column, its field, unit, format and meaning.
- reference/report.md: the report to fill.
- reference/checks.md: stop rules and checks to run before answering.
- reference/example.md: the report filled on a demo project (an example of the format, not of the figures).

Calls, in this order. Each call is one page: the report shows that page and says when there are more,
so do not read further pages. Pass weeks as a number.
[steps]

Between the two calls and around call 2:
- After call 1, if la.schedule_state.stale is true or edited_since_last_schedule is not null, say so and
  ask the user whether to export anyway or to press F9 in P6 first; wait for the answer.
- If a file already exists at <path>, call 2 is refused: ask the user whether to replace it, and only on
  a yes repeat call 2 with the same arguments and overwrite=true.
- If the file is open in Excel, call 2 is refused: ask the user to close it, then run call 2 again.

[rules]

For this skill:
- The counts per category overlap (an activity can be in progress and finishing): never add them up.
- File paths are written exactly as returned.
