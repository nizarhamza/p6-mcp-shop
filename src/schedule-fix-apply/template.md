Fix the logic of project {project}: the dangling ends with their suggested links and the redundant links that can go without moving dates or leaving an open end, as two dry runs; nothing is applied before the user's explicit yes.

This skill gives you every figure: you copy fields, you never compute them.
- reference/spec.json: the calls, the slots (each a field of one call) and the tables.
- reference/fields.md: for every slot and table column, its field, unit, format and meaning.
- reference/report.md: the report to fill.
- reference/checks.md: stop rules, checks before applying and before answering.
- reference/example.md: the report filled on a demo project (an example of the format, not of the figures).

Calls, in this order. Calls 3 and 4 are dry runs: they write nothing and each returns a confirmation_token
that you keep for yourself and never show.
[steps]

[rules]

For this skill:
- The links to add are the suggestions of p6_dangling (dg.fix_items, every page); the links to remove are
  rd.fix_ids (links that do not drive and that leave every open activity a predecessor and a successor).
  Never add or remove a link of your own choosing.
- Links of completed predecessors are not candidates here: they stay.

After the report, wait for the user's answer to the question:
- No, or no explicit yes: nothing is applied; say so.
- The user leaves some links out: run the dry run concerned again with the remaining items (add) or ids
  (delete), write the report again from its result and ask again: a token belongs to the arguments of its
  own dry run.
- Explicit yes: call p6_add_relationships again with exactly the arguments of its dry run, dry_run=false and
  that dry run's confirmation_token, then p6_delete_relationships the same way (each only when its dry run
  ran and would_refuse was false). P6 must be closed. Never show a token.
- Then report the backup taken and the result of each call, and ask the user to open P6 and press F9.
  Suggest the schedule-quality-audit skill once the F9 is done, to see the logic checks again.
