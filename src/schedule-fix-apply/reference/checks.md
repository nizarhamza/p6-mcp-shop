# Checks before answering

## Stop rules (write the sentence, then stop)

- p6_dangling says the project is not found: repeat its message and stop.
- add_error and del_error are both set (nothing to add, nothing to remove): write the report, say "The logic
  has nothing this skill can fix: no dangling end has a suggested link and no redundant link can go safely",
  and stop: ask no question.

## Cross-checks (each pair must be equal)

1. dg.schedule_state.data_date = rd.schedule_state.data_date (same data date in both reads).

If the pair differs, the project changed between the calls: run the calls again once. If it still differs,
say so and apply nothing.

## Before applying (only after the report)

- The user said yes in their own words: a question, a "maybe" or a silence is not a yes.
- Each apply call has exactly the arguments of the dry run the user approved (items= of add, ids= of del),
  dry_run=false and that dry run's confirmation_token. Leaving links out needs a new dry run and a new yes.
- A dry run whose would_refuse is true is never applied: show its reasons instead.
- The confirmation tokens are never shown to the user.

## Before sending

- Every number, date and count is a slot or a table cell of reference/fields.md, copied from its field and
  written in its format. Nothing was added, subtracted, divided, counted or matched by you.
- The links to add come only from dg.fix_items and the links to remove only from rd.fix_ids: never a link of
  your own choosing, never a link of a completed predecessor.
- The stale warning is kept only when stale is true, the "No link to add" block only when add_error is set,
  the "No link to remove" block only when del_error is set.
- Headings and sentences are in the user's language; values, IDs, names and number formats exactly as
  formatted.
