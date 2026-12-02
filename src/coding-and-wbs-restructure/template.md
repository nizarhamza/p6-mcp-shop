Code and/or move the activities of project {project} that a rule selects, as dry runs: the activities matched and the plan of each change; nothing is applied before the user's explicit yes.

This skill gives you every figure: you copy fields, you never compute them.
- reference/spec.json: the calls, the slots (each a field of one call) and the tables.
- reference/fields.md: for every slot and table column, its field, unit, format and meaning.
- reference/report.md: the report to fill.
- reference/checks.md: stop rules, checks before applying and before answering.
- reference/example.md: the report filled on a demo project (an example of the format, not of the figures).

Calls, in this order. They are dry runs: they write nothing and each returns a confirmation_token that you keep
for yourself and never show.
[steps]

[rules]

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
