# Fields of Activity logic trace

Generated from reference/spec.json by the catalog build. Each slot of reference/report.md is copied from one field of one call; write it in its format, never compute it.

## Calls

1. act = p6_get_activity(project="{project}", task_code="{task_code}"): the activity: status, dates, float, calendar, constraint, link counts.
2. pred = p6_get_relationships(project="{project}", task_code="{task_code}", direction="pred", limit=20): its predecessors.
3. succ = p6_get_relationships(project="{project}", task_code="{task_code}", direction="succ", limit=20): its successors.
4. drv = p6_driving_path(project="{project}", activity="{task_code}", limit=15): the predecessors that drive its early dates and what starts each chain.
5. fo = p6_float_origin(project="{project}", task_code="{task_code}", limit=15): the successors that set its late dates, up to the source of its float. If this call returns an error, keep its message as fo.error (its other fields are null).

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
- {task_code}: Activity ID of the activity to trace, as given

## Units

- d: days of each activity's calendar (hours / hours per day)
- count: a count

## Slots

| Slot | Field (call.path) | Unit | Format | None | Meaning |
|-|-|-|-|-|-|
| data_date | act.schedule_state.data_date |  | date | n/a | data date |
| last_f9 | act.schedule_state.last_schedule_date |  | datetime | n/a | last schedule run (F9) in P6 |
| stale | act.schedule_state.stale |  | flag | n/a | changed by this server after the last F9 |
| act_name | act.task_name |  | text | n/a | activity name |
| act_type | act.task_type |  | text | n/a | activity type |
| act_status | act.status_code |  | text | n/a | activity status |
| act_wbs | act.wbs_name |  | text | n/a | WBS node name |
| act_calendar | act.calendar.name |  | text | n/a | calendar name |
| act_cstr | act.cstr_label |  | text | none | primary constraint |
| act_cstr_date | act.cstr_date |  | date | none | primary constraint date |
| act_actual_start | act.act_start_date |  | date | not started | actual start |
| act_es | act.early_start_date |  | date | n/a | early start |
| act_ef | act.early_end_date |  | date | n/a | early finish |
| act_ls | act.late_start_date |  | date | n/a | late start |
| act_lf | act.late_end_date |  | date | n/a | late finish |
| act_rem_d | act.rem_dur_d | d | n1 | n/a | remaining duration |
| act_tf | act.total_float_d | d | n1 | n/a | total float |
| act_ff | act.free_float_d | d | n1 | n/a | free float |
| act_longest | act.driving_path_flag |  | text | n/a | on the longest path (Y or N) |
| n_pred | act.predecessor_count | count | int | n/a | predecessors |
| n_succ | act.successor_count | count | int | n/a | successors |
| lag_basis | pred.lag_rule.basis |  | text | n/a | calendar that converts lag days |
| fo_error | fo.error |  | text | n/a | why the float origin failed (null: it worked) |
| origin_type | fo.origin.type |  | text | n/a | source of the late dates |
| origin_activity | fo.['origin.task_code', 'origin.task_name'] |  | id_name | n/a | activity at the source (null: several sources) |
| origin_date | fo.origin.date |  | date | n/a | date at the source |
| must_finish | fo.must_finish |  | date | none | project must finish by date |
| project_finish | fo.project_finish |  | date | n/a | project finish of the last F9 |
| explanation | fo.explanation |  | text | n/a | the float origin in words |

## Table preds

By project, Activity ID, type.

Rows: pred.rows, in the order returned, at most 20.
When pred.next_offset is not null, add the line: Showing the first <returned> of <total> predecessors. (returned and total of pred).
No rows: write 'No predecessor: an open start.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Predecessor | other_code + other_name |  | id_name | n/a |  |
| Project | other_project |  | text | n/a |  |
| Type | type |  | text | n/a |  |
| Lag (d) | lag_d | d | n1 | n/a |  |

## Table succs

By project, Activity ID, type.

Rows: succ.rows, in the order returned, at most 20.
When succ.next_offset is not null, add the line: Showing the first <returned> of <total> successors. (returned and total of succ).
No rows: write 'No successor: an open end.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Successor | other_code + other_name |  | id_name | n/a |  |
| Project | other_project |  | text | n/a |  |
| Type | type |  | text | n/a |  |
| Lag (d) | lag_d | d | n1 | n/a |  |

## Table drivers

Level 0 = the activity, then its open driving predecessors.

Rows: drv.rows, in the order returned, at most 15.
When drv.next_offset is not null, add the line: Showing the first <returned> of <total> activities. (returned and total of drv).
No rows: write 'No driving predecessor.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Level | level |  | int | n/a |  |
| Activity | task_code + task_name |  | id_name | n/a |  |
| Early start | early_start |  | date | n/a |  |
| Early finish | early_finish |  | date | n/a |  |
| Total float (d) | total_float_d | d | n1 | n/a |  |
| Drives | successor + successor_name |  | id_name | n/a |  |
| Link | type |  | text | n/a |  |
| Lag (d) | lag_d | d | n1 | n/a |  |

## Table roots

What starts each driving chain.

Rows: drv.drivers_at_root, in the order returned, at most 10 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 10 items, add the line: Only the first 10 chain starts are shown.
No rows: write 'No chain start found.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Activity | task_code + task_name |  | id_name | n/a |  |
| Starts from | type |  | text | n/a |  |
| Date | date |  | date | n/a |  |

## Table gaps

Late gap of each successor link, smallest first: 0 = it sets the late dates.

Rows: fo.successor_gaps, in the order returned, at most 10 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 10 items, add the line: Only the first 10 successor links are shown.
No rows: write 'No successor link.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Successor | successor + successor_name |  | id_name | n/a |  |
| Type | type |  | text | n/a |  |
| Lag (d) | lag_d | d | n1 | n/a |  |
| Late gap (d) | gap_d | d | n1 | n/a |  |

## Table chain

Level 0 = the activity, then the successors that set the late dates, by level.

Rows: fo.rows, in the order returned, at most 15.
When fo.next_offset is not null, add the line: Showing the first <returned> of <total> activities. (returned and total of fo).
No rows: write 'No activity in the chain.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Level | level |  | int | n/a |  |
| Activity | task_code + task_name |  | id_name | n/a |  |
| Late start | late_start |  | date | n/a |  |
| Late finish | late_finish |  | date | n/a |  |
| Total float (d) | total_float_d | d | n1 | n/a |  |
| Controlled by | controlled_by.0.successor + controlled_by.0.successor_name |  | id_name | source |  |
| Link | controlled_by.0.type |  | text |  |  |
| Lag (d) | controlled_by.0.lag_d | d | n1 |  |  |

## Cross-checks (equal values)

- data date: activity, driving path: act.schedule_state.data_date = drv.data_date = drv.schedule_state.data_date
- data date: activity, float origin: act.schedule_state.data_date = fo.schedule_state.data_date
- predecessors: activity, relationships: act.predecessor_count = pred.total
- successors: activity, relationships: act.successor_count = succ.total
- total float: activity, driving path: act.total_float_d = drv.target.total_float_d
- total float: activity, float origin: act.total_float_d = fo.activity.total_float_d
- early finish: activity, driving path: act.early_end_date = drv.target.early_finish
- late finish: activity, float origin: act.late_end_date = fo.activity.late_finish
