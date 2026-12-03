# Checks before answering

## Stop rules (write the sentence, then stop)

- A call says the project is not found: "Project <project> was not found: check the Project ID (p6_list_projects)."
- p6_project_summary says the baseline is not found: repeat its message and stop.
- Before call 2, sum.schedule_state.stale is true or edited_since_last_schedule is not null: "The schedule of
  <project> was changed after its last F9: export anyway, or press F9 in P6 first?" Wait for the answer.
- p6_export_html_dashboard says the file already exists: "<path> already exists: replace it?" Only after the
  user's yes, run call 2 again with the same arguments and overwrite=true. Never pass overwrite=true
  without that yes.
- p6_export_html_dashboard says it cannot write the file: "Close <path>, then tell me to export again." Run
  call 2 again only when the user says so.
- Any other error of call 2 (path not .html, folder missing, unknown weight or resource): repeat its message
  and stop.

## Cross-checks (each pair must be equal)

1. sum.schedule_state.data_date = dash.schedule_state.data_date (same data date).
2. sum.schedule_state.last_schedule_date = dash.schedule_state.last_schedule_date (same last F9).
3. sum.baseline.used = dash.baseline (same baseline).

If a pair differs, the database changed between the calls: say which pair differs and ask the user to
export again once the F9 in P6 is done.

## Before sending

- Every number, date and count is a slot or a table cell of reference/fields.md, copied from its field
  and written in its format. Nothing was added, subtracted, divided, counted or matched by you.
- The cost line is kept only when dash.headline.cost is returned (a project with costs).
- Every note of dash.notes and every warning of dash.warnings is listed, in their order.
- The stale and no baseline blocks are kept only when their slot says so.
- Headings and sentences are in the user's language; values, IDs, names, file paths and number formats
  exactly as formatted.
