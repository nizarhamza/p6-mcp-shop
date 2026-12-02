---
name: p6-coding-and-wbs-restructure
description: "Assign an activity code value to, and/or move to another WBS node, every activity of a P6 project that a rule selects (the filters of p6_query_activities: name, Activity ID prefix, WBS name, status, float, dates, codes, UDFs), with Activity IDs to leave out: dry runs with the activities matched and the plan, applied only on the user's explicit yes, then F9 in P6 for the moves. Use when the user asks to code, recode or move a group of activities, or to restructure the WBS or the activity codes of a schedule."
---
<!-- p6mcp skill: written by P6 MCP Settings, overwritten on the next install -->
<!-- p6mcp files: ["reference/report.md", "reference/checks.md", "reference/spec.json", "reference/fields.md", "reference/example.md"] -->

# Coding and WBS restructure

Inputs (take them from the user's message; ask for a required one that is missing, use the default when an optional one is empty):
- project: Project ID as shown in P6
- filter: The rule that selects the activities: the filters of p6_query_activities (name_contains, code_prefix, wbs_name_contains, status, max_total_float_days, start_after, finish_before, code_type with code_value, udf_filter), all to hold
- exclude: Activity IDs the rule selects that must not change, separated by commas (empty: none) (may be empty)
- code_type: Activity code type to assign (empty: no code change) (may be empty)
- code_value: Code value of that type to assign (its short name or its name) (may be empty)
- wbs: WBS node to move the activities to, as p6_list_wbs shows its code (empty: no move) (may be empty)

Code and/or move the activities of project <project> that a rule selects, as dry runs: the activities matched and the plan of each change; nothing is applied before the user's explicit yes.

This skill gives you every figure: you copy fields, you never compute them.
- reference/spec.json: the calls, the slots (each a field of one call) and the tables.
- reference/fields.md: for every slot and table column, its field, unit, format and meaning.
- reference/report.md: the report to fill.
- reference/checks.md: stop rules, checks before applying and before answering.
- reference/example.md: the report filled on a demo project (an example of the format, not of the figures).

Calls, in this order. They are dry runs: they write nothing and each returns a confirmation_token that you keep
for yourself and never show.
1. codes = p6_update_activity_codes(project="<project>", where=<the activity filter>, exclude=["<exclude>"], set={"code_type": "<code_type>", "code_value": "<code_value>"}): dry run of the code value on every activity the rule selects (nothing is written). <the activity filter> is a JSON value you build from the argument filter as this skill says (never its text). In exclude=[...], write one list item per value of the argument exclude (values separated by commas: "A,B" gives "A", "B"); leave exclude out when it is empty. Make this call only when <code_type> is given; when it is empty, skip it (its fields are null). If this call returns an error, keep its message as codes.error (its other fields are null).
2. move = p6_move_activities(project="<project>", where=<the activity filter>, exclude=["<exclude>"], set={"wbs": "<wbs>"}): dry run of the move of every activity the rule selects to that WBS node (nothing is written). <the activity filter> is a JSON value you build from the argument filter as this skill says (never its text). In exclude=[...], write one list item per value of the argument exclude (values separated by commas: "A,B" gives "A", "B"); leave exclude out when it is empty. Make this call only when <wbs> is given; when it is empty, skip it (its fields are null). If this call returns an error, keep its message as move.error (its other fields are null).
Leave out an argument whose value is empty (code_type, code_value, exclude, wbs).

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
- Build the activity filter from the user's rule as a JSON object of the filters of p6_query_activities, all to
  hold: name_contains, code_prefix (Activity ID prefix), wbs_name_contains, status (not_started, in_progress,
  completed), max_total_float_days, start_after, finish_before (YYYY-MM-DD), code_type with code_value (and
  include_child_codes), udf_filter. Example: the key wbs_name_contains with the text "Pre-commissioning".
  When the rule names single activities, put them in code_prefix only if they share a prefix; else ask the
  user for a rule.
- Before the dry runs, you may call p6_query_activities with the same filters (one page) to show the user what
  the rule selects; the report's figures still come from the dry runs.
- At most 500 activities per call: a rule that selects more is refused; narrow it.

After the report, wait for the user's answer to the question:
- No, or no explicit yes: nothing is applied; say so.
- The user leaves some activities out: run the dry runs again with them added to exclude, write the report again
  from their results and ask again: a token belongs to the arguments of its own dry run.
- Explicit yes: call p6_update_activity_codes again with exactly the arguments of its dry run, dry_run=false and
  that dry run's confirmation_token, then p6_move_activities the same way (each only when its dry run ran and
  would_refuse was false). P6 must be closed. Never show a token.
- Then report the backup taken and the result of each call. After a move, ask the user to open P6 and press F9;
  a code change alone moves no date.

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
