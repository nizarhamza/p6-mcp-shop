# Edit audit trail of {project}

Data date {data_date}, last schedule run (F9) {last_f9}. Read only: nothing was written to the database. The edit log lists the confirmed writes of MCP for Primavera P6 only: changes made in P6 itself are not in it.

[if: stale]
Warning: {project} was changed by this server after its last F9: {stale_writes} confirmed writes ({stale_entries} log entries), the last one at {stale_at}: {stale_change}. Its dates, float and paths are out of date until it is rescheduled in P6 (F9).
[end if]
[if not: stale]
{project} has no change of this server since its last F9: its dates and float are those of that run.
[end if]

## Changes

Log entries of {project}: {changes} (only those at or after the date given, when one was given). Newest first, one row per changed row of the database; the rows of one confirmed call share their commit. The Change text names the values before and after.

[table: changes]

Edit log folder: {log_dir}.

## Backups

Backup copies in {backup_folder}: {backups}. A backup taken before a change is what can undo it; "Backup in force" is the backup the server had taken when the change was made (none: no backup was in force).

[table: backups]

## Actions

Only the actions that apply:

[if: stale]
- Reschedule {project} in P6 (F9) before trusting its dates and float: it was changed after its last F9.
[end if]
[if not: backups]
- No backup in the backup folder: turn on backups before writes in MCP for Primavera P6 Settings before the next change.
[end if]
- To undo a change, ask for a restore of a backup taken before it: a dry run first, applied only after your explicit yes, with P6 closed. It replaces the whole database: every change made after that backup is lost and is marked undone in this log.
