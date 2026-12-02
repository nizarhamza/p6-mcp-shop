---
name: p6-portfolio-review
description: "Portfolio review of an EPS of P6 projects at a glance: one row per project with its finish against the baseline and the must finish date, lowest float, negative float and critical counts, % complete, SPI, CPI, whether it changed after its last F9 and its DCMA grade, worst project first, with the portfolio totals and the follow-up each finding calls for (read only). Use when the user asks how the projects of an EPS or of the portfolio are doing, which project is the latest or the most at risk, or for a portfolio or program report."
---
<!-- p6mcp skill: written by P6 MCP Settings, overwritten on the next install -->
<!-- p6mcp files: ["reference/report.md", "reference/checks.md", "reference/spec.json", "reference/fields.md", "reference/example.md"] -->

# Portfolio review

Inputs (take them from the user's message; ask for a required one that is missing, use the default when an optional one is empty):
- eps: EPS ID whose projects to review, with the EPS below it

Portfolio review of the projects of EPS <eps> and the EPS below it, read only: each project's finish against its baseline and must finish date, float, % complete, SPI, CPI and DCMA grade, worst first, with the portfolio totals. Nothing is written to the database.

This skill gives you every figure: you copy fields, you never compute them.
- reference/spec.json: the calls, the slots (each a field of one call) and the tables.
- reference/fields.md: for every slot and table column, its field, unit, format and meaning.
- reference/report.md: the report to fill.
- reference/checks.md: stop rules and checks to run before answering.
- reference/example.md: the report filled on a demo database (an example of the format, not of the figures).

Calls, in this order. Each call is one page: the report shows that page and says when there are more,
so do not read further pages.
1. pf = p6_portfolio(eps="<eps>", sort="finish_variance", dcma=true, limit=25): one row per project of the EPS and the EPS below it (baselines and templates left out), latest against its baseline first, with the DCMA grade, and the totals of every project.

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
- The counts of the "At a glance" list come from the totals of the call, which cover every project of the EPS
  even when the table shows only the first page.
- dcma=true makes the call slower on large projects (about a second each): it is part of the review.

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
