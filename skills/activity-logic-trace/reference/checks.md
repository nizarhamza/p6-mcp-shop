# Checks before answering

## Stop rules (write the sentence, then stop)

- A call says the project is not found: "Project <project> was not found: check the Project ID (p6_list_projects)."
- p6_get_activity says the activity is not found: "Activity <task_code> was not found in <project>: check the
  Activity ID (p6_query_activities)."

## Warnings (fixed sentences of report.md)

- schedule_state.stale is true: keep the warning that the project changed after its last F9.
- fo returned an error (fo.error not null, for example a completed activity, which has no float to explain):
  keep its sentence and leave out the late gaps, the chain and the float origin.

## Cross-checks (each group must be equal)

1. act.schedule_state.data_date = drv.data_date = drv.schedule_state.data_date (same data date).
2. act.schedule_state.data_date = fo.schedule_state.data_date (skip when fo returned an error).
3. act.predecessor_count = pred.total and act.successor_count = succ.total (same links).
4. act.total_float_d = drv.target.total_float_d.
5. act.total_float_d = fo.activity.total_float_d (skip when fo returned an error).
6. act.early_end_date = drv.target.early_finish.
7. act.late_end_date = fo.activity.late_finish (skip when fo returned an error).

If a group differs, the database changed between the calls: run the five calls again once. If it still
differs, say which group differs and do not publish the figures it concerns.

## Before sending

- Every number, date and count is a slot or a table cell of reference/fields.md, copied from its field
  and written in its format. Nothing was added, subtracted, divided, counted or matched by you.
- A driving link and a late gap are copied from drv and fo, never worked out from two dates.
- The tables keep the rows in the order returned and stop at their cap (predecessors 20, successors 20,
  driving activities 15, chain starts 10, successor links 10, chain 15). A table whose call has more pages
  (next_offset not null) ends with its line "Showing the first <returned> of <total> ...", both numbers
  copied from that call.
- Every activity is written "Activity ID - name".
- Nothing was changed: any change to the logic is the user's, in P6 or through a dry run they confirm
  explicitly, then F9 in P6.
- Headings and sentences are in the user's language; values, IDs, names and number formats exactly as
  formatted.
