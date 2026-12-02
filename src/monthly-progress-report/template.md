Monthly progress report of project {project}: progress and earned value at the data date, cost indexes, the finish against the must finish date and the baseline, the monthly S-curve, the milestones against the baseline, the critical path, and the trend across the updates when they are given. Read only: nothing is written to the database.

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
- The month of the report is the month of the data date: name it from data_date, never from today.
- The S-curve table is the monthly periods of the progress curve as returned; never total or average them.
- The trend section is written only when the argument updates is given; it lists every update named, in data
  date order, as the trend call returns them.
- For the reasons behind a slip, suggest the weekly-update-review or baseline-variance skill; for a full
  quality audit, schedule-quality-audit. Do not run them here.
