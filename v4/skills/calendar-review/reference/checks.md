# Checks before answering

## Stop rules (write the sentence, then stop)

- A call says the project is not found: "Project <project> was not found: check the Project ID (p6_list_projects)."
- p6_calendar_check says the project has no data date, start or finish: repeat its message and stop.

## Cross-checks (each group must be equal)

1. cc.project = cal.project (same project in both calls).

If it differs, run the two calls again once. If it still differs, say so and do not publish the figures.

## Before sending

- Every number, date and count is a slot or a table cell of reference/fields.md, copied from its field
  and written in its format. Nothing was added, subtracted, divided, counted or matched by you.
- The calendars table keeps the order returned and stops at 10 rows ("Only the first 10 calendars are
  shown." when cc.calendars holds more). The findings table keeps the order returned and stops at 20 rows;
  when cc.next_offset is not null it ends with "Showing the first <returned> of <total> calendar findings."
  and the counts per kind and per severity still cover every finding.
- The proposals are the fixed sentences of report.md whose slot is not 0. No calendar was changed, and the
  report never offers to change one: the user makes the changes in P6, then reschedules (F9).
- The warning block is kept only when schedule_state.stale is true.
- Headings and sentences are in the user's language; values, IDs, names, dates and the detail texts exactly
  as returned.
