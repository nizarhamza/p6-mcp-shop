# Fields of Edit audit trail

Generated from reference/spec.json by the catalog build. Each slot of reference/report.md is copied from one field of one call; write it in its format, never compute it.

## Calls

1. log = p6_edit_log(project="{project}", since="{since}", limit=20): the confirmed writes on the project, newest first, and whether it changed after its last F9.
2. bk = p6_list_backups(limit=10): the backup copies in the backup folder, newest first.
Leave out an argument whose value is empty (since).

## Formats

- text: the value as returned
- int: the whole number, a comma between thousands: 1,227
- date: the first 10 characters: YYYY-MM-DD
- datetime: the first 16 characters: YYYY-MM-DD HH:MM
- n0: the number as written in the result rounded to a whole number, halves away from zero, a comma between thousands: 12,345
- n1: the same to 1 decimal: 12,345.6 (-104274.95 gives -104,275.0)
- n2: the same to 2 decimals: 12,345.67
- pct1: the same to 1 decimal, then %: 49.7%
- flag: yes for true, no for false
- id_name: the two fields joined: ID - Name (the ID alone when the name is null, the none text when the ID is null)
- list: the items of the list in their order, joined by a comma and a space: in_progress, finishing
- A null value is written as the slot's or column's none text (n/a unless stated).
- [if: slot] is true for true, a number other than 0, a text or list that is not empty.

## Arguments

- {project}: Project ID as shown in P6, as given
- {since}: Only the changes at or after this date (YYYY-MM-DD or YYYY-MM-DD HH:MM; empty: every change), as given

## Units

- count: a count

## Slots

| Slot | Field (call.path) | Unit | Format | None | Meaning |
|-|-|-|-|-|-|
| data_date | log.schedule_state.data_date |  | date | n/a | data date |
| last_f9 | log.schedule_state.last_schedule_date |  | datetime | n/a | last schedule run (F9) in P6 |
| stale | log.schedule_state.stale |  | flag | n/a | changed by this server after the last F9 |
| stale_at | log.schedule_state.edited_since_last_schedule.at |  | datetime | n/a | time of the last change since the last F9 |
| stale_change | log.schedule_state.edited_since_last_schedule.change |  | text | n/a | the last change since the last F9 |
| stale_writes | log.schedule_state.edited_since_last_schedule.writes | count | int | n/a | confirmed writes since the last F9 (one per confirmed call) |
| stale_entries | log.schedule_state.edited_since_last_schedule.log_entries | count | int | n/a | log entries since the last F9 (one per changed row) |
| changes | log.total | count | int | n/a | log entries of the project (at or after the date given) |
| log_dir | log.log_dir |  | text | n/a | folder of the edit log |
| backups | bk.total | count | int | n/a | backup copies in the backup folder |
| backup_folder | bk.folder |  | text | n/a | backup folder |

## Table changes

One row per changed row of the database, newest first; one commit per confirmed call.

Rows: log.rows, in the order returned, at most 20.
When log.next_offset is not null, add the line: Showing the first <returned> of <total> log entries. (returned and total of log).
No rows: write 'No change of this server is logged for this project.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| When | ts |  | datetime | n/a |  |
| Operation | operation |  | text | n/a |  |
| Change | summary |  | text | n/a |  |
| Commit | commit |  | text | n/a |  |
| Backup in force | backup |  | text | none |  |
| Undone | undone |  | flag | n/a |  |
| Made stale | stale_projects |  | list | none |  |

## Table backups

Newest first.

Rows: bk.rows, in the order returned, at most 10.
When bk.next_offset is not null, add the line: Showing the first <returned> of <total> backups. (returned and total of bk).
No rows: write 'No backup in the backup folder.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Backup | name |  | text | n/a |  |
| Taken at | taken_at |  | datetime | n/a |  |
| Kind | kind |  | text | n/a |  |
| Size (MB) | size_mb |  | n1 | n/a |  |
| Of this database | this_database |  | flag | n/a |  |
