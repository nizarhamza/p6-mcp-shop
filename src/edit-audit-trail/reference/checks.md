# Checks before answering

## Stop rules (write the sentence, then stop)

- A call says the project is not found: "Project <project> was not found: check the Project ID (p6_list_projects)."
- p6_edit_log refuses the date given: "The date <since> was not understood: give it as YYYY-MM-DD or
  YYYY-MM-DD HH:MM."

## Warnings (fixed sentences of report.md)

- schedule_state.stale is true: keep the block that says the project changed after its last F9, with the
  last change, and the action to reschedule it in P6 (F9).
- bk.total is 0: keep the action about backups before writes.

## Cross-checks

There is no field shared by the two calls. The schedule state comes from p6_edit_log only.

## Before sending

- Every number, date and count is a slot or a table cell of reference/fields.md, copied from its field
  and written in its format. Nothing was added, subtracted, divided, counted or matched by you: no count of
  changes per tool or per day.
- The changes table keeps the order returned (newest first) and stops at 20 rows; when log.next_offset is
  not null it ends with "Showing the first <returned> of <total> log entries.". The backups table stops at
  10 rows the same way ("Showing the first <returned> of <total> backups.").
- A row whose Undone is yes was made after a backup that a restore copied back: it is no longer in the
  database.
- Nothing was restored: undoing a change is the user's decision, through a dry run of the backup restore
  they confirm explicitly.
- Headings and sentences are in the user's language; values, IDs, names, dates and the change texts exactly
  as returned.
