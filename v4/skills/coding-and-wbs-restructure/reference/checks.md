# Checks before answering

## Stop rules (write the sentence, then stop)

- The project is not found (a call says so): repeat its message and stop.
- code_type and wbs are both empty: "Give an activity code type and value to assign, a WBS node to move to, or
  both." Then stop.
- Every call that ran has an error (no activity matched, more than 500 activities): write the report, then say
  "Nothing to apply: narrow or widen the rule and run this skill again", and stop: ask no question.

## Cross-checks (each pair must be equal)

1. codes.filter.to_change = move.filter.to_change (both dry runs cover the same activities), when both ran.

If the pair differs, the project changed between the calls: run both dry runs again once. If it still differs,
say so and apply nothing.

## Before applying (only after the report)

- The user said yes in their own words: a question, a "maybe" or a silence is not a yes.
- Each apply call has exactly the arguments of the dry run the user approved (where=, exclude=, set=),
  dry_run=false and that dry run's confirmation_token. Leaving activities out means a new dry run with them in
  exclude, and a new yes.
- A dry run whose would_refuse is true, or that returned an error, is never applied.
- The confirmation tokens are never shown to the user.

## Before sending

- Every number, date and count is a slot or a table cell of reference/fields.md, copied from its field and
  written in its format. Nothing was added, subtracted, divided, counted or matched by you.
- The activities changed are only the ones the rule selects, less exclude: never an activity of your own choosing.
- The blocks with fixed wording (error, would be refused) are kept only when their slot is true.
- Headings and sentences are in the user's language; values, IDs, names and number formats exactly as
  formatted.
