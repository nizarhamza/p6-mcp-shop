Edit audit trail of project {project}: what MCP for Primavera P6 changed in it and when (one page of its edit log, newest first; only the changes at or after the date given, when the argument since is given), whether the project changed after its last F9 and by what, and the backup copies a change can be undone with. Read only: nothing is written to the database.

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
- The edit log lists the confirmed writes of this server only: changes made in P6 itself are not in it.
- Copy the Change text of each row as returned; never total the changes per tool or per day from the rows.
- Restore nothing: undoing a change is a restore of a backup taken before it (the app's backup restore), a
  dry run first, applied only after the user's explicit yes in a separate request (it replaces the whole
  database). This skill names no write tool and makes no write call.
