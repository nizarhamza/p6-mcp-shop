---
name: p6-schedule-risk
description: "Monte Carlo schedule risk of a P6 project on this server's CPM engine: finish dates at p10, p50, p80 and p90, the chance to finish on time, the p80 buffer, milestones, the activities that drive the finish most often, optional risk events and correlated durations, and the assumptions (read only). Use when the user asks how likely the finish date is, for a risk analysis, a confidence level, a schedule contingency or the effect of risk events."
---
<!-- p6mcp skill: written by P6 MCP Settings, overwritten on the next install -->
<!-- p6mcp files: ["reference/report.md", "reference/checks.md", "reference/spec.json", "reference/fields.md", "reference/example.md"] -->

# Schedule risk (Monte Carlo)

Inputs (take them from the user's message; ask for a required one that is missing, use the default when an optional one is empty):
- project: Project ID as shown in P6
- iterations: Monte Carlo iterations (100 to 5000) (default 1000)
- seed: Random seed: the same seed gives the same result (default 1)
- risks: Optional risk events: for each, an id, a name, a probability (0 to 1 or a percent) and the days it adds when it fires (a number, or min, likely and max) to some activities (Activity IDs, a WBS code, or an activity code value) (may be empty)
- correlations: Optional groups of activities whose durations move together: for each, a coefficient from 0 to 1 and the activities (Activity IDs, a WBS code, or an activity code value) (may be empty)

Schedule risk of project <project>: a Monte Carlo simulation of <iterations> iterations (seed <seed>) on this server's CPM engine gives the finish dates at p10, p50, p80 and p90, the chance to finish on time, the p80 buffer, the milestones and the activities most often on the critical path. Read only: nothing is written to the database.

This skill gives you every figure: you copy fields, you never compute them.
- reference/spec.json: the calls, the slots (each a field of one call) and the tables.
- reference/fields.md: for every slot and table column, its field, unit, format and meaning.
- reference/report.md: the report to fill.
- reference/checks.md: stop rules and checks to run before answering.
- reference/example.md: the report filled on a demo project (an example of the format, not of the figures).

Calls, in this order. Each call is one page: the report shows that page and says when there are more,
so do not read further pages.
1. cv = p6_cpm_validate(project="<project>", limit=5): the engine against the last F9: the simulation runs on it.
2. rk = p6_schedule_risk(project="<project>", iterations=<iterations>, seed=<seed>, risks=<the risk events>, correlations=<the correlation groups>, limit=15): Monte Carlo: finish percentiles, chances, milestones, drivers, weeks, risk events, correlations. <the correlation groups> is a JSON value you build from the argument correlations as this skill says (never its text). <the risk events> is a JSON value you build from the argument risks as this skill says (never its text).
Leave out an argument whose value is empty (correlations, risks).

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
- The caveat of the result is copied as it is, in the user's language: never present the percentiles as a
  forecast without it.
- The same project, iterations and seed give the same figures: say which seed was used, and run again with
  another seed only when the user asks.
- Other ranges (by Activity ID, WBS or activity code, or three-point estimates in UDFs) are arguments of
  p6_schedule_risk: use them only when the user gives the ranges, and say which were used.
- Risk events and correlations are used only when the user gives them (risks, correlations); without them
  leave both keys out of the call. Build them as JSON lists of objects, with the user's values only:
  1. The risk events: one object per event, with the keys id (a short text such as R1, or the P6 Risk ID),
     name, probability (a number from 0 to 1: 30 % is 0.3) and impact. impact holds add_days (a number of
     days of each activity's calendar, or an object with min, likely and max; negative for an opportunity)
     and one selector: task_codes (a list of Activity IDs), wbs (a WBS code) or code_type with code_value.
  2. The correlation groups: one object per group, with the keys coefficient (0 to 1) and one selector:
     task_codes, wbs, or code_type with code_value. An activity in two groups stays in the first.
  When a probability, an impact or a selector is missing, ask before the calls.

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
