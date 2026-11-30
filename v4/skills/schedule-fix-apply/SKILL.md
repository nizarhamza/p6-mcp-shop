---
name: p6-schedule-fix-apply
description: "Fix the logic findings of a P6 schedule audit: the dangling ends with their suggested links and the redundant links (transitive, duplicate, marked deleted) that can go safely, both as dry runs with their plans, applied only on the user's explicit yes, then F9 in P6. Use when the user asks to fix the dangling ends or redundant links an audit found, or to clean up the logic of a schedule."
---
<!-- p6mcp skill: written by P6 MCP Settings, overwritten on the next install -->
<!-- p6mcp files: ["reference/report.md", "reference/checks.md", "reference/spec.json", "reference/fields.md", "reference/example.md"] -->

# Schedule fix apply

Inputs (take them from the user's message; ask for a required one that is missing, use the default when an optional one is empty):
- project: Project ID as shown in P6

Fix the logic of project <project>: the dangling ends with their suggested links and the redundant links that can go without moving dates or leaving an open end, as two dry runs; nothing is applied before the user's explicit yes.

This skill gives you every figure: you copy fields, you never compute them.
- reference/spec.json: the calls, the slots (each a field of one call) and the tables.
- reference/fields.md: for every slot and table column, its field, unit, format and meaning.
- reference/report.md: the report to fill.
- reference/checks.md: stop rules, checks before applying and before answering.
- reference/example.md: the report filled on a demo project (an example of the format, not of the figures).

Calls, in this order. Calls 3 and 4 are dry runs: they write nothing and each returns a confirmation_token
that you keep for yourself and never show.
1. dg = p6_dangling(project="<project>", limit=15): open starts and open finishes with a suggested link, and every suggestion as one item list.
2. rd = p6_redundant_links(project="<project>", categories=["transitive", "duplicate", "marked_deleted"], limit=15): redundant links, and the ones that can go safely.
3. add = p6_add_relationships(project="<project>", items=<dg.fix_items>): dry run of every suggested link (nothing is written). <dg.fix_items> is the field fix_items of the result of dg: when it is null, missing or an empty list, skip this call (its fields are null). If this call returns an error, keep its message as add.error (its other fields are null).
4. del = p6_delete_relationships(project="<project>", ids=<rd.fix_ids>): dry run of the removals (nothing is written). <rd.fix_ids> is the field fix_ids of the result of rd: when it is null, missing or an empty list, skip this call (its fields are null). If this call returns an error, keep its message as del.error (its other fields are null).

Write the report:
1. Start from reference/report.md. Replace each slot placeholder (a slot name in curly braces) by the field
   named in spec.json slots (call and path), written in the slot's format (reference/fields.md). An argument
   written <name> in these instructions is the placeholder of that name in curly braces in report.md and
   checks.md: the value given (an empty optional argument is left out of the calls).
2. Replace each line [table: name] by that table: one row per item of its list, in the order returned, at
   most its cap, every cell in its column's format, the heads as in spec.json. A table with a totals entry
   ends with its Total row, taken from the totals of its call, never from adding the rows. Only a table
   built from the rows list of its call ends, when that call has more pages (next_offset not null), with
   the line "Showing the first <returned> of <total> <noun>." (returned and total of that call). A table
   built from another list or dict of the call (weeks, paths, roots, causes, counts...) ends with "Only the
   first <cap> <noun> are shown." when that list is longer than the cap, and never with a Showing line. An
   empty list gives the table's empty text; a call that failed or was skipped gives no table, and so does a
   list under a part of the result that holds only an error.
3. Keep the lines between [if: slot] and [end if] only when the slot is true (true, a number other than 0,
   a text or list that is not empty, an ID - name whose ID is not null), the lines between [if not: slot]
   and [end if] only when it is not; remove the markers.
4. Numbers: take the number as written in the result and round it, halves away from zero, to the decimals
   of its format (-104274.95 in n1 is -104,275.0); whole numbers and counts take a comma between thousands
   (1,227), also in the Showing lines. A null value is written as the slot's or column's none text, and so
   is an ID - name whose ID is null. A field that a result or a row leaves out is null (the app leaves null
   values out of its rows).
5. Never add, subtract, divide, count rows or match rows of two results: a figure that is not a slot or a
   table cell is left out. Ignore the note fields of the tools unless a slot names them.
6. Write the headings and sentences in the user's language; keep values, IDs, names and number formats
   exactly as formatted.
7. Run reference/checks.md before answering. Report a failed cross-check, never hide it; say nothing about
   the checks that pass.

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

Reference files in this skill's folder (read the ones the steps need):
- reference/report.md
- reference/checks.md
- reference/spec.json
- reference/fields.md
- reference/example.md

## Rules for every P6 skill

Name projects by Project ID and activities by Activity ID. Dates, float and the critical path come from the
last P6 schedule run (F9): when a result carries schedule_state and it says stale, warn the user (in the
skill's warning block when it has one). Durations and float are in days unless a column says otherwise. When
the skill shows one page of a list, keep to that page; otherwise read every page you rely on (offset =
next_offset). Only for a skill that writes: writes take two calls; the first one (dry_run=true, the default)
only returns the plan and a confirmation_token; repeat it with dry_run=false and that token only after the
user's explicit yes to that plan. After a write, ask the user to open P6 and press F9.
