Time impact analysis of project {project}: the delay event is a fragnet of new activities linked to the network, inserted in memory by this server's CPM engine. The report gives the fragnet activities' dates and float, the delay to the project finish and to the milestones, the driving path from the fragnet to the finish and the assumptions. Nothing is written to the database.

The fragnet as the user gave it: {fragnet}
Milestones to compare (empty: every open milestone): {milestones}

This skill gives you every figure: you copy fields, you never compute them.
- reference/spec.json: the calls, the slots (each a field of one call) and the tables.
- reference/fields.md: for every slot and table column, its field, unit, format and meaning.
- reference/report.md: the report to fill.
- reference/checks.md: stop rules and checks to run before answering.
- reference/example.md: the report filled on a demo project (an example of the format, not of the figures).

Calls, in this order. Each call is one page: the report shows that page and says when there are more,
so do not read further pages.
[steps]

[rules]

[word]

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
