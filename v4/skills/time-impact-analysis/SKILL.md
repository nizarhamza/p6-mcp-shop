---
name: p6-time-impact-analysis
description: "Time impact analysis of a delay event on a P6 project: the event is a fragnet of new activities linked to existing ones, inserted in memory by this server's CPM engine (the database is never written); reports the fragnet activities' dates and float, the delay to the project finish and to the milestones, the driving path from the fragnet to the finish and the assumptions (open ends, DCMA before and after). Use when the user asks for a time impact analysis, a fragnet, or the effect of a delay event or a change on the finish."
---
<!-- p6mcp skill: written by P6 MCP Settings, overwritten on the next install -->
<!-- p6mcp files: ["reference/report.md", "reference/checks.md", "reference/spec.json", "reference/fields.md", "reference/example.md"] -->

# Time impact analysis (fragnet)

Inputs (take them from the user's message; ask for a required one that is missing, use the default when an optional one is empty):
- project: Project ID as shown in P6
- fragnet: The delay event: each new activity (a new Activity ID, name, duration in days, type: task, start milestone or finish milestone) and each link (predecessor, successor, type FS, SS, FF or SF, lag in days) to existing activities or to each other
- milestones: Activity IDs of the milestones to compare, separated by commas (empty: every open milestone) (may be empty)

Time impact analysis of project <project>: the delay event is a fragnet of new activities linked to the network, inserted in memory by this server's CPM engine. The report gives the fragnet activities' dates and float, the delay to the project finish and to the milestones, the driving path from the fragnet to the finish and the assumptions. Nothing is written to the database.

The fragnet as the user gave it: <fragnet>
Milestones to compare (empty: every open milestone): <milestones>

This skill gives you every figure: you copy fields, you never compute them.
- reference/spec.json: the calls, the slots (each a field of one call) and the tables.
- reference/fields.md: for every slot and table column, its field, unit, format and meaning.
- reference/report.md: the report to fill.
- reference/checks.md: stop rules and checks to run before answering.
- reference/example.md: the report filled on a demo project (an example of the format, not of the figures).

Calls, in this order. Each call is one page: the report shows that page and says when there are more,
so do not read further pages.
1. cv = p6_cpm_validate(project="<project>", limit=5): the engine against the last F9: the analysis runs on it.
2. wi = p6_schedule_whatif(project="<project>", edits=<the fragnet edits>, milestones=["<milestones>"], limit=10): the fragnet inserted in memory: its dates, the impact, the driving path, the assumptions. <the fragnet edits> is a JSON value you build from the argument fragnet as this skill says (never its text). In milestones=[...], write one list item per value of the argument milestones (values separated by commas: "A,B" gives "A", "B"); leave milestones out when it is empty.
Leave out an argument whose value is empty (milestones).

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

Save as Word: after the report, ask once whether the user wants it as a Word document. On a yes, call
p6_export_report with markdown = the report exactly as you wrote it (every heading, line and table, no figure
changed), path = the .docx path the user gives (a remote client gives file_name instead and hands the user the
download link), project = the Project ID the report is about (left out for a report on several projects), and
prepared_by, revision, company, colors or template (a .docx or .dotx of the user's) only when the user gives
them. The tool writes the file only, never the database.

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
- The delays are the delay fields of the fragnet impact: never work one out from two dates.

Nothing is changed in P6. To put the fragnet into the schedule, the user works on a copy of the project
(in P6, or with the MCP tool that adds activities when edits are allowed: dry run first, then their explicit yes)
and reschedules it in P6 (F9). This skill itself only reads.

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
