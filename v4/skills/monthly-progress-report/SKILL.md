---
name: p6-monthly-progress-report
description: "Monthly progress report of a P6 project in one call list: progress % and earned value at the data date, cost indexes, the finish against the must finish date and the baseline, the monthly S-curve, the milestones against the baseline, the critical path, and the trend across the updates when they are given (read only). Use when the user asks for a monthly report, a monthly progress report or a month-end status of a project."
---
<!-- p6mcp skill: written by P6 MCP Settings, overwritten on the next install -->
<!-- p6mcp files: ["reference/report.md", "reference/checks.md", "reference/spec.json", "reference/fields.md", "reference/example.md"] -->

# Monthly progress report

Inputs (take them from the user's message; ask for a required one that is missing, use the default when an optional one is empty):
- project: Project ID as shown in P6
- baseline: Project ID of the baseline (empty: the project baseline) (may be empty)
- updates: Project IDs of the earlier updates and this one, separated by commas, for the trend section (empty: no trend) (may be empty)

Monthly progress report of project <project>: progress and earned value at the data date, cost indexes, the finish against the must finish date and the baseline, the monthly S-curve, the milestones against the baseline, the critical path, and the trend across the updates when they are given. Read only: nothing is written to the database.

This skill gives you every figure: you copy fields, you never compute them.
- reference/spec.json: the calls, the slots (each a field of one call) and the tables.
- reference/fields.md: for every slot and table column, its field, unit, format and meaning.
- reference/report.md: the report to fill.
- reference/checks.md: stop rules and checks to run before answering.
- reference/example.md: the report filled on a demo project (an example of the format, not of the figures).

Calls, in this order. Each call is one page: the report shows that page and says when there are more,
so do not read further pages.
1. sum = p6_project_summary(project="<project>", baseline="<baseline>"): progress %, baseline, finish, cost earned value, schedule state.
2. pc = p6_progress_curve(project="<project>", period="month", baseline="<baseline>"): monthly S-curve: baseline, planned, actual and earned units, SPI to date. If this call returns an error, keep its message as pc.error (its other fields are null).
3. ms = p6_milestones(project="<project>", baseline="<baseline>", limit=30): every milestone against the baseline, with counts.
4. cp = p6_critical_path(project="<project>", fields=["task_name", "status_code", "early_start_date", "early_end_date", "rem_dur_d", "total_float_d"], limit=15): critical open activities and the critical definition.
5. t = p6_trend(projects=["<updates>"], limit=20): the trend across the updates given (skipped when updates is empty). In projects=[...], write one list item per value of the argument updates (values separated by commas: "A,B" gives "A", "B"); leave projects out when it is empty. Make this call only when <updates> is given; when it is empty, skip it (its fields are null).
Leave out an argument whose value is empty (baseline, updates).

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
- The month of the report is the month of the data date: name it from data_date, never from today.
- The S-curve table is the monthly periods of the progress curve as returned; never total or average them.
- The trend section is written only when the argument updates is given; it lists every update named, in data
  date order, as the trend call returns them.
- For the reasons behind a slip, suggest the weekly-update-review or baseline-variance skill; for a full
  quality audit, schedule-quality-audit. Do not run them here.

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
