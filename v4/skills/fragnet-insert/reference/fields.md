# Fields of Fragnet insert

Generated from reference/spec.json by the catalog build. Each slot of reference/report.md is copied from one field of one call; write it in its format, never compute it.

## Calls

1. wi = p6_schedule_whatif(project="{project}", edits=<the fragnet edits>, limit=10): the fragnet in memory: its dates, the delay to the project finish, the engine's trust, and the fragnet as the items to write (fragnet.insert_items). <the fragnet edits> is a JSON value you build from the argument fragnet as this skill says (never its text).
2. add = p6_add_activities(project="{project}", items=<wi.fragnet.insert_items>): dry run of the new activities with their relationships (nothing is written). <wi.fragnet.insert_items> is the field fragnet.insert_items of the result of wi: when it is null, missing or an empty list, skip this call (its fields are null). If this call returns an error, keep its message as add.error (its other fields are null).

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
- {fragnet}: The approved fragnet, as given to the time impact analysis: each new activity (a new Activity ID, name, duration in days, type: task, start milestone or finish milestone) and each link (predecessor, successor, type FS, SS, FF or SF, lag in days) to existing activities or to each other, as given; the calls take <the fragnet edits> built from it

## Units

- wd proj: working days of the project calendar
- cd: calendar days
- d: days of each activity's calendar (hours / hours per day)

## Slots

| Slot | Field (call.path) | Unit | Format | None | Meaning |
|-|-|-|-|-|-|
| data_date | wi.schedule_state.data_date |  | date | n/a | data date of the project |
| last_f9 | wi.schedule_state.last_schedule_date |  | datetime | n/a | last schedule run (F9) |
| stale | wi.schedule_state.stale |  | flag | n/a | changed by this server after its last F9 |
| match_rate | wi.engine.match_rate |  | n2 | n/a | share of open activities on which this server's CPM engine matches the last F9 |
| engine_trusted | wi.engine.trusted |  | flag | n/a | engine trusted (match rate 0.99 or more): the delays below can be relied on |
| finish_before | wi.fragnet.impact.project_finish.before |  | date | n/a | project finish before the fragnet (the last F9) |
| finish_after | wi.fragnet.impact.project_finish.after |  | date | n/a | project finish with the fragnet (engine, in memory) |
| finish_delay_cd | wi.fragnet.impact.project_finish.delay_cd | cd | n1 | n/a | delay of the project finish, calendar days |
| finish_delay_wd | wi.fragnet.impact.project_finish.delay_wd | wd proj | n1 | n/a | delay of the project finish, working days of the project calendar |
| drives_finish | wi.fragnet.driving_path.drives_finish |  | flag | n/a | the fragnet drives the project finish |
| add_error | add.error |  | text | n/a | why the dry run did not run (no fragnet activity) |
| add_refuse | add.would_refuse |  | flag | n/a | writing the fragnet would be refused |
| add_data_date | add.data_date |  | date | n/a | data date the new activities' dates sit at until F9 |

## Table fragnet

The fragnet activities with the engine's dates and float (in memory).

Rows: wi.fragnet.activities, in the order returned, at most 20 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 20 items, add the line: Only the first 20 fragnet activities are shown.
No rows: write 'No fragnet activity.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Activity | task_code + task_name |  | id_name | n/a |  |
| Type | task_type |  | text | n/a |  |
| Duration (d) | original_d | d | n1 | n/a |  |
| WBS | wbs_code |  | text | n/a |  |
| Early start | early_start |  | date | n/a |  |
| Early finish | early_finish |  | date | n/a |  |
| Total float (d) | total_float_d | d | n1 | n/a |  |
| Predecessors | predecessors |  | list | none |  |
| Successors | successors |  | list | none |  |

## Table add_plan

The plan of the dry run: its first line, then one line per new activity and per relationship.

Rows: add.would_do, in the order returned, at most 40 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 40 items, add the line: Only the first 40 plan lines are shown.
No rows: write 'Nothing to write.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| To write | (the row itself) |  | text | n/a |  |

## Table add_reasons

Why writing the fragnet would be refused.

Rows: add.refuse_reasons, in the order returned, at most 10 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 10 items, add the line: Only the first 10 reasons are shown.
No rows: write 'No reason to refuse.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Reason | (the row itself) |  | text | n/a |  |

## Cross-checks (equal values)

- the new activities sit at the data date of the analysed schedule: wi.schedule_state.data_date = add.data_date
