# Checks before answering

## Stop rules (write the sentence, then stop)

- p6_schedule_whatif refuses the fragnet (an Activity ID already used, an unknown activity, a loop): repeat its
  message and stop; nothing is written.
- add_error is set: write the report, then say "Nothing to write: the fragnet has no new activity", and stop: ask
  no question.

## Cross-checks (each pair must be equal)

1. wi.schedule_state.data_date = add.data_date (the dry run writes into the schedule that was analysed).

If the pair differs, the project changed between the calls: run both calls again once. If it still differs, say so
and write nothing.

## Before applying (only after the report)

- The user said yes in their own words: a question, a "maybe" or a silence is not a yes.
- The apply call is p6_add_activities with exactly the items of the dry run (wi.fragnet.insert_items),
  dry_run=false and that dry run's confirmation_token. A changed fragnet needs a new analysis, a new dry run and
  a new yes.
- A dry run whose would_refuse is true is never applied: show its reasons instead.
- The confirmation token is never shown to the user.

## Before sending

- Every number, date and count is a slot or a table cell of reference/fields.md, copied from its field and
  written in its format. Nothing was added, subtracted, divided, counted or matched by you: the delays are the
  delay fields of the fragnet impact.
- The activities and links written are only those of the fragnet the user gave: never one of your own.
- The warnings are kept only when their slot says so (stale true, engine_trusted false).
- Headings and sentences are in the user's language; values, IDs, names and number formats exactly as
  formatted.
