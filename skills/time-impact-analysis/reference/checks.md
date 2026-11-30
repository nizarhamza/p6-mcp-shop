# Checks before answering

## Before the calls (write the sentence, then stop)

- A new activity of the fragnet has no predecessor or no successor among the links given: "Fragnet activity <Activity ID> has no predecessor (or no successor): give the link that ties it to the network, else the engine would start it at the data date or leave its finish open." Ask for the link; do not run the analysis.
- A new activity has no duration and is not a milestone, or a link names an activity that is neither existing nor new: ask for it; do not run the analysis.

## Stop rules (write the sentence, then stop)

- A call says the project is not found: "Project <project> was not found: check the Project ID (p6_list_projects)."
- A call says the project has no data date: "Project <project> has no data date: schedule it once in P6 (F9), then run the analysis again."
- p6_schedule_whatif returns an error (an Activity ID that already exists, a link that closes a loop, an unknown WBS or calendar): repeat its message and stop.
- wi.engine.trusted is false: write the title, the data date line and the Stop block of report.md, nothing else (no figure of the what-if).
- A row of the fragnet table shows none under Predecessors or Successors, or the open ends table lists a fragnet activity: "Fragnet activity <Activity ID> is not tied to the network: <Left with>. Give the missing link and run the analysis again." Do not publish the impact.

## Warnings (fixed sentences of report.md)

- schedule_state.stale is true: keep the warning that the project changed after its last F9.
- The finish delay is not 0: keep the warning; it is 0: keep the sentence that the fragnet is absorbed by float.
- drives_finish is false: keep the sentence that no fragnet activity drives the finish.

## Cross-checks (each group must be equal)

1. cv.schedule_state.data_date = wi.schedule_state.data_date (same data date).
2. cv.match_rate = wi.engine.match_rate (same engine).
3. cv.project_finish.stored = wi.project_finish.before = wi.fragnet.impact.project_finish.before (before = the last F9).
4. wi.project_finish.after = wi.fragnet.impact.project_finish.after.

If a group differs, the database changed between the calls: run the two calls again once. If it still
differs, say which group differs and do not publish the figures it concerns.

## Before sending

- Every number, date and count is a slot or a table cell of reference/fields.md, copied from its field
  and written in its format. Nothing was added, subtracted, divided, counted or matched by you: the delays
  are the delay fields of the what-if, never worked out from two dates.
- The tables keep the rows in the order returned and stop at their cap (edits 40, fragnet activities 20,
  milestones 15, driving path 30, become critical 10, activities that move 10, open ends 10). The table of
  activities that move ends, when wi has more pages (next_offset not null), with "Showing the first
  <returned> of <total> activities that move.", both numbers copied from wi.
- Every activity is written "Activity ID - name".
- The report says that nothing was written: the fragnet runs in memory. Any real change needs the user's
  explicit yes, then F9 in P6.
- Headings and sentences are in the user's language; values, IDs, names and number formats exactly as
  formatted.
