---
name: p6-fragnet-insert
description: "Write an approved fragnet (the new activities and links of a time impact analysis) into a P6 project: the what-if of the fragnet first (its dates, the delay to the project finish, the engine's trust), then a dry run of the new activities with their relationships, applied only on the user's explicit yes, then F9 in P6. Use when the user asks to insert, add or write an approved fragnet, a change order or a delay event into the schedule."
---
<!-- p6mcp skill: written by P6 MCP Settings, overwritten on the next install -->
<!-- p6mcp files: ["reference/report.md", "reference/checks.md", "reference/spec.json", "reference/fields.md", "reference/example.md"] -->

# Fragnet insert

Inputs (take them from the user's message; ask for a required one that is missing, use the default when an optional one is empty):
- project: Project ID as shown in P6
- fragnet: The approved fragnet, as given to the time impact analysis: each new activity (a new Activity ID, name, duration in days, type: task, start milestone or finish milestone) and each link (predecessor, successor, type FS, SS, FF or SF, lag in days) to existing activities or to each other

Write an approved fragnet into project <project>: first the fragnet in memory (its dates, the delay to the project finish), then a dry run of the new activities and their relationships; nothing is written before the user's explicit yes.

This skill gives you every figure: you copy fields, you never compute them.
- reference/spec.json: the calls, the slots (each a field of one call) and the tables.
- reference/fields.md: for every slot and table column, its field, unit, format and meaning.
- reference/report.md: the report to fill.
- reference/checks.md: stop rules, checks before applying and before answering.
- reference/example.md: the report filled on a demo project (an example of the format, not of the figures).

Calls, in this order. Call 2 is a dry run: it writes nothing and returns a confirmation_token that you keep for
yourself and never show.
1. wi = p6_schedule_whatif(project="<project>", edits=<the fragnet edits>, limit=10): the fragnet in memory: its dates, the delay to the project finish, the engine's trust, and the fragnet as the items to write (fragnet.insert_items). <the fragnet edits> is a JSON value you build from the argument fragnet as this skill says (never its text).
2. add = p6_add_activities(project="<project>", items=<wi.fragnet.insert_items>): dry run of the new activities with their relationships (nothing is written). <wi.fragnet.insert_items> is the field fragnet.insert_items of the result of wi: when it is null, missing or an empty list, skip this call (its fields are null). If this call returns an error, keep its message as add.error (its other fields are null).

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
- Build the fragnet edits from the fragnet the user gave: a JSON list of edit objects, in this order.
  1. One add_activity edit per new activity, with the keys op "add_activity", task_code (the new Activity
     ID), task_name, original_days (the duration in days) and task_type "task". A start milestone is
     task_type "start_milestone", a finish milestone "finish_milestone", both without original_days. Add wbs (a WBS
     code), calendar (a calendar name), or constraint with constraint_date, only when the user gives them.
  2. Then one add_link edit per link, with the keys op "add_link", predecessor_code, successor_code and
     rel_type "FS" (or "SS", "FF", "SF"), and lag_days only when the user gives a lag.
  Use the Activity IDs, names, durations, types and lags exactly as given: never invent one. When the
  fragnet is ambiguous (a duration, a type or a link end missing), ask before the calls.
- Every new activity needs at least one predecessor and one successor (checks.md): a fragnet left open
  would start at the data date or end nowhere.
- The items written are wi.fragnet.insert_items, the fragnet exactly as analysed: never build or change them
  yourself. When the user changes the fragnet, run both calls again.

After the report, wait for the user's answer to the question:
- No, or no explicit yes: nothing is written; say so.
- Explicit yes: call p6_add_activities again with exactly the items of its dry run, dry_run=false and that dry
  run's confirmation_token (only when would_refuse was false). P6 must be closed. Never show the token.
- Then report the backup taken and the activities written, and ask the user to open P6 and press F9. Suggest the
  logic-date-integrity skill after the F9, to check the engine against P6's new dates.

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
