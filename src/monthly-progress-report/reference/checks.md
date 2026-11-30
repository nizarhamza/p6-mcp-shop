# Checks before answering

## Stop rules (write the sentence, then stop)

- p6_project_summary says the project is not found: repeat its message and stop.
- data_date is null: write "{project} has no data date: schedule it in P6 (F9) first, then ask again" and stop.

## Warnings (fixed wording in report.md)

- stale is true: keep the warning block, first in the report.
- bl_used is null (no baseline): the earned and planned figures, SPI and the baseline variances show n/a; say
  once, after the Progress list, "No baseline: set a project baseline in P6 or give baseline=".
- pc_error is set: keep the "No S-curve" block; the S-curve table is left out.
- The trend call was skipped (updates empty): the trend section is left out; never write a trend yourself.

## Cross-checks (each must hold)

1. sum.schedule_state.data_date = ms.schedule_state.data_date = cp.schedule_state.data_date (same data date
   in every call).

If it fails, the project changed between the calls: run the calls again once. If it still fails, say so.

## Before sending

- Every number, date and count is a slot or a table cell of reference/fields.md, copied from its field and
  written in its format. Nothing was added, subtracted, divided, counted or matched by you.
- Each table keeps the items in the order returned and stops at its cap, with its Showing or "Only the first"
  line when the call says there are more.
- Headings and sentences are in the user's language; values, IDs, names and number formats exactly as
  formatted.
