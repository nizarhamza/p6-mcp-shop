# Checks before answering

## Stop rules (write the sentence, then stop)

- p6_portfolio says the EPS is not found: repeat its message (it lists the EPS IDs) and stop.
- projects is 0: "EPS <eps> holds no project (baselines and template projects are not counted)." Then stop.

## Cross-checks (each pair must be equal)

1. pf.total = pf.totals.projects (the projects listed and the totals' count).

If the pair differs, call p6_portfolio again once. If it still differs, say so and give the table only.

## Before sending

- Every number, date and count is a slot or a table cell of reference/fields.md, copied from its field and
  written in its format. Nothing was added, subtracted, divided, counted or matched by you: the counts of the
  "At a glance" list come from the totals, never from the rows.
- The projects table keeps the rows in the order returned and stops at its cap (25). When the call has more
  pages (next_offset not null) it ends with its line "Showing the first <returned> of <total> projects.", both
  numbers copied from the call.
- Each Follow-up line is kept only when its slot is true, with its wording; add no other advice.
- Projects are written "Project ID - name". Template projects and baselines are never listed, counted or
  mentioned.
- Headings and sentences are in the user's language; values, IDs, names and number formats exactly as
  formatted.
