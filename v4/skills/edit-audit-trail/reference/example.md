# Edit audit trail of DEMO-SS225

Data date 2026-10-26, last schedule run (F9) 2026-10-26 17:30. Read only: nothing was written to the database. The edit log lists the confirmed writes of MCP for Primavera P6 only: changes made in P6 itself are not in it.

Warning: DEMO-SS225 was changed by this server after its last F9: 2 confirmed writes (2 log entries), the last one at 2026-10-27T09:20: Add relationship CON-BLD-1040 -> CON-SEC-1040 FS lag 0 d. Its dates, float and paths are out of date until it is rescheduled in P6 (F9).

## Changes

Log entries of DEMO-SS225: 2 (only those at or after the date given, when one was given). Newest first, one row per changed row of the database; the rows of one confirmed call share their commit. The Change text names the values before and after.

| When | Operation | Change | Commit | Backup in force | Undone | Made stale |
|-|-|-|-|-|-|-|
| 2026-10-27T09:20 | add_relationship | Add relationship CON-BLD-1040 -> CON-SEC-1040 FS lag 0 d | demo00000002 | none | no | DEMO-SS225 |
| 2026-10-27T09:12 | update_activity | CON-BLD-1040: remaining duration 24 d -> 26 d | demo00000001 | none | no | DEMO-SS225 |

Edit log folder: C:\P6\demo\editlog.

## Backups

Backup copies in C:\P6\demo\backups: 3. A backup taken before a change is what can undo it; "Backup in force" is the backup the server had taken when the change was made (none: no backup was in force).

| Backup | Taken at | Kind | Size (MB) | Of this database |
|-|-|-|-|-|
| demo_20261026_180000_3.db | 2026-10-26T18:00 | backup | 0.5 | yes |
| demo_20261026_180000_2.db | 2026-10-26T18:00 | backup | 0.3 | yes |
| demo_20261026_180000.db | 2026-10-26T18:00 | backup | 0.1 | yes |

## Actions

Only the actions that apply:

- Reschedule DEMO-SS225 in P6 (F9) before trusting its dates and float: it was changed after its last F9.
- To undo a change, ask for a restore of a backup taken before it: a dry run first, applied only after your explicit yes, with P6 closed. It replaces the whole database: every change made after that backup is lost and is marked undone in this log.
