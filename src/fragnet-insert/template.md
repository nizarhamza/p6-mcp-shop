Write an approved fragnet into project {project}: first the fragnet in memory (its dates, the delay to the project finish), then a dry run of the new activities and their relationships; nothing is written before the user's explicit yes.

This skill gives you every figure: you copy fields, you never compute them.
- reference/spec.json: the calls, the slots (each a field of one call) and the tables.
- reference/fields.md: for every slot and table column, its field, unit, format and meaning.
- reference/report.md: the report to fill.
- reference/checks.md: stop rules, checks before applying and before answering.
- reference/example.md: the report filled on a demo project (an example of the format, not of the figures).

Calls, in this order. Call 2 is a dry run: it writes nothing and returns a confirmation_token that you keep for
yourself and never show.
[steps]

[rules]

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
