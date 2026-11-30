# Fields of Time impact analysis (fragnet)

Generated from reference/spec.json by the catalog build. Each slot of reference/report.md is copied from one field of one call; write it in its format, never compute it.

## Calls

1. cv = p6_cpm_validate(project="{project}", limit=5): the engine against the last F9: the analysis runs on it.
2. wi = p6_schedule_whatif(project="{project}", edits=<the fragnet edits>, milestones=["{milestones}"], limit=10): the fragnet inserted in memory: its dates, the impact, the driving path, the assumptions. <the fragnet edits> is a JSON value you build from the argument fragnet as this skill says (never its text). In milestones=[...], write one list item per value of the argument milestones (values separated by commas: "A,B" gives "A", "B"); leave milestones out when it is empty.
Leave out an argument whose value is empty (milestones).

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
- {fragnet}: The delay event: each new activity (a new Activity ID, name, duration in days, type: task, start milestone or finish milestone) and each link (predecessor, successor, type FS, SS, FF or SF, lag in days) to existing activities or to each other, as given; the calls take <the fragnet edits> built from it
- {milestones}: Activity IDs of the milestones to compare, separated by commas (empty: every open milestone), as given

## Units

- wd proj: working days of the project calendar
- cd: calendar days
- d: days of each activity's calendar (hours / hours per day)
- count: a count

## Slots

| Slot | Field (call.path) | Unit | Format | None | Meaning |
|-|-|-|-|-|-|
| data_date | wi.schedule_state.data_date |  | date | n/a | data date |
| last_f9 | wi.schedule_state.last_schedule_date |  | datetime | n/a | last schedule run (F9) in P6 |
| stale | wi.schedule_state.stale |  | flag | n/a | changed by this server after the last F9 |
| match_rate | cv.match_rate |  | n2 | n/a | share of open activities the engine reproduces (1.00 = all) |
| engine_trusted | wi.engine.trusted |  | flag | n/a | engine matches the last F9 (rate >= 0.99) |
| engine_mismatched | wi.engine.open_mismatched | count | int | n/a | open activities differing from the last F9 |
| finish_before | wi.fragnet.impact.project_finish.before |  | date | n/a | project finish of the last F9 |
| finish_after | wi.fragnet.impact.project_finish.after |  | date | n/a | project finish with the fragnet |
| finish_delay_cd | wi.fragnet.impact.project_finish.delay_cd | cd | n1 | n/a | finish after - before |
| finish_delay_wd | wi.fragnet.impact.project_finish.delay_wd | wd proj | n1 | n/a | same, working days of the project calendar |
| finish_activity | wi.fragnet.impact.project_finish.finish_activity |  | text | n/a | finish activity with the fragnet |
| impact_calendar | wi.fragnet.impact.calendar |  | text | n/a | project calendar of the working day delays |
| ms_total | wi.fragnet.impact.milestones_total | count | int | n/a | milestones compared |
| ms_delayed | wi.fragnet.impact.milestones_delayed | count | int | n/a | milestones the fragnet delays |
| drives_finish | wi.fragnet.driving_path.drives_finish |  | flag | n/a | a fragnet activity drives the project finish |
| path_count | wi.fragnet.driving_path.count | count | int | n/a | activities on the driving path from the fragnet to the finish |
| fc_definition | wi.float_change.definition |  | text | n/a | definition of critical used |
| critical_before | wi.float_change.critical_before | count | int | n/a | critical open activities before (existing ones) |
| critical_after | wi.float_change.critical_after | count | int | n/a | same, with the fragnet |
| became_critical | wi.float_change.became_critical | count | int | n/a | existing open activities that become critical |
| changed_total | wi.total | count | int | n/a | existing activities whose dates or float move |
| flag_count | wi.assumptions.flag_count | count | int | n/a | assumption flags raised |
| dcma_failed_before | wi.assumptions.dcma.failed_before |  | list | none | DCMA checks failed on the last F9 |
| dcma_failed_after | wi.assumptions.dcma.failed_after |  | list | none | DCMA checks failed with the fragnet |
| dcma_newly_failed | wi.assumptions.dcma.newly_failed |  | list | none | checks the fragnet makes fail |
| dcma_no_longer_failed | wi.assumptions.dcma.no_longer_failed |  | list | none | checks the fragnet makes pass |
| caveat | wi.caveat |  | text | n/a | what the engine dates do not check |

## Table edits

The fragnet as the engine applied it, in order.

Rows: wi.edits, in the order returned, at most 40 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 40 items, add the line: Only the first 40 edits are shown.
No rows: write 'No edit.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Edit as applied | (the row itself) |  | text | n/a |  |

## Table fragnet

The fragnet activities with the engine's dates and float.

Rows: wi.fragnet.activities, in the order returned, at most 20 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 20 items, add the line: Only the first 20 fragnet activities are shown.
No rows: write 'No fragnet activity.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Activity | task_code + task_name |  | id_name | n/a |  |
| Type | task_type |  | text | n/a |  |
| Duration (d) | original_d | d | n1 | n/a |  |
| Early start | early_start |  | date | n/a |  |
| Early finish | early_finish |  | date | n/a |  |
| Late finish | late_finish |  | date | n/a |  |
| Total float (d) | total_float_d | d | n1 | n/a |  |
| Free float (d) | free_float_d | d | n1 | n/a |  |
| Critical | critical |  | flag | n/a |  |
| Predecessors | predecessors |  | list | none |  |
| Successors | successors |  | list | none |  |

## Table milestones

Milestones before and after the fragnet, most delayed first.

Rows: wi.fragnet.impact.milestones, in the order returned, at most 15 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 15 items, add the line: Only the first 15 milestones are shown.
No rows: write 'No open milestone to compare.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Milestone | task_code + task_name |  | id_name | n/a |  |
| Before | date_before |  | date | n/a |  |
| After | date_after |  | date | n/a |  |
| Delay (cd) | delay_cd | cd | n1 | n/a |  |
| Delay (wd proj) | delay_wd | wd proj | n1 | n/a |  |

## Table path

From the fragnet to the project finish, in network order.

Rows: wi.fragnet.driving_path.rows, in the order returned, at most 30 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 30 items, add the line: Only the first 30 activities of the driving path are shown.
No rows: write 'No fragnet activity drives the project finish.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Activity | task_code + task_name |  | id_name | n/a |  |
| Fragnet | fragnet |  | flag | n/a |  |
| Early start | early_start |  | date | n/a |  |
| Early finish | early_finish |  | date | n/a |  |
| Total float (d) | total_float_d | d | n1 | n/a |  |
| Driven by | driven_by |  | list | none |  |
| On the finish | on_project_finish |  | flag | n/a |  |

## Table became

Existing open activities that become critical.

Rows: wi.float_change.became_critical_rows, in the order returned, at most 10 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 10 items, add the line: Only the first 10 activities are shown.
No rows: write 'No existing activity becomes critical.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Activity | task_code + task_name |  | id_name | n/a |  |
| Total float before (d) | total_float_d_before | d | n1 | n/a |  |
| Total float after (d) | total_float_d_after | d | n1 | n/a |  |

## Table changed

Existing activities whose dates or float move, largest finish change first.

Rows: wi.rows, in the order returned, at most 10.
When wi.next_offset is not null, add the line: Showing the first <returned> of <total> activities that move. (returned and total of wi).
No rows: write 'No existing activity moves.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Activity | task_code + task_name |  | id_name | n/a |  |
| Early finish before | early_finish_before |  | date | n/a |  |
| Early finish after | early_finish_after |  | date | n/a |  |
| Finish change (cd) | finish_delta_cd | cd | n1 | n/a |  |
| Total float before (d) | total_float_d_before | d | n1 | n/a |  |
| Total float after (d) | total_float_d_after | d | n1 | n/a |  |

## Table open_ends

Activities left without a predecessor or a successor.

Rows: wi.assumptions.open_ends, in the order returned, at most 10 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 10 items, add the line: Only the first 10 open ends are shown.
No rows: write 'No open end: every fragnet activity has a predecessor and a successor.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Activity | task_code + task_name |  | id_name | n/a |  |
| Left with | left_with |  | text | n/a |  |
| Edit | edit |  | text | n/a |  |

## Cross-checks (equal values)

- same data date: cv.schedule_state.data_date = wi.schedule_state.data_date
- same engine match rate: cv.match_rate = wi.engine.match_rate
- project finish before the fragnet = the last F9: cv.project_finish.stored = wi.project_finish.before = wi.fragnet.impact.project_finish.before
- project finish with the fragnet: wi.project_finish.after = wi.fragnet.impact.project_finish.after
