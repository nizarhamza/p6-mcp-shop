# Checks before answering

## Stop rules (write the sentence, then stop)

- A call says the project is not found: "Project <project> was not found: check the Project ID (p6_list_projects)."
- Before call 2, la.schedule_state.stale is true or edited_since_last_schedule is not null: "The schedule of
  <project> was changed after its last F9: export anyway, or press F9 in P6 first?" Wait for the answer.
- p6_export_lookahead says the file already exists: "<path> already exists: replace it?" Only after the
  user's yes, run call 2 again with the same arguments and overwrite=true. Never pass overwrite=true
  without that yes.
- p6_export_lookahead says it cannot write the file (open in Excel): "Close <path> in Excel, then tell me
  to export again." Run call 2 again only when the user says so.
- Any other error of call 2 (path not .xlsx, folder missing, weeks out of range, a day grid longer than its
  limit): repeat its message and stop.

## Cross-checks (each group must be equal)

1. la.data_date = xl.data_date = xl.schedule_state.data_date (same data date).
2. la.schedule_state.last_schedule_date = xl.schedule_state.last_schedule_date (same last F9).
3. la.window.from = xl.window.from and la.window.to = xl.window.to (same window).
4. la.total = xl.counts.critical (the critical activities listed are those the workbook counts).
5. la.critical_definition = xl.critical_definition.

If a group differs, the database changed between the calls: say which group differs and ask the user to
export again once the F9 in P6 is done.

## Before sending

- Every number, date and count is a slot or a table cell of reference/fields.md, copied from its field
  and written in its format. Nothing was added, subtracted, divided, counted or matched by you.
- The counts per category are copied from xl.counts, never added up: they overlap.
- The critical table keeps the rows of la in the order returned and stops at 15; when la has more pages
  (next_offset not null) it ends with "Showing the first <returned> of <total> critical activities.", both
  numbers copied from la.
- Every warning of xl.warnings is listed.
- Every activity is written "Activity ID - name"; the file path exactly as returned.
- Headings and sentences are in the user's language; values, IDs, names, file paths and number formats
  exactly as formatted.
