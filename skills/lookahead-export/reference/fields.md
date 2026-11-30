# Fields of Look-ahead workbook

Generated from reference/spec.json by the catalog build. Each slot of reference/report.md is copied from one field of one call; write it in its format, never compute it.

## Calls

1. la = p6_lookahead(project="{project}", weeks={weeks}, wbs_name_contains="{wbs}", critical_only=true, fields=["task_name", "status_code", "total_float_d"], limit=15): before the file: data date, schedule state, the window and its critical activities.
2. xl = p6_export_lookahead(project="{project}", path="{path}", weeks={weeks}, grid="{grid}", wbs_name_contains="{wbs}"): writes the workbook (never the database): rows written, counts per category, warnings.
Leave out an argument whose value is empty (wbs).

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
- {path}: Full path of the .xlsx file to write, as given
- {weeks}: Look-ahead length in weeks from the data date (1 to 52), as given
- {grid}: Bar grid: auto (days up to 6 weeks, else weeks), day or week, as given
- {wbs}: Text the WBS name must contain (may be empty: the whole project), as given

## Units

- d: days of each activity's calendar (hours / hours per day)
- count: a count

## Slots

| Slot | Field (call.path) | Unit | Format | None | Meaning |
|-|-|-|-|-|-|
| data_date | xl.data_date |  | date | n/a | data date of the project |
| last_f9 | la.schedule_state.last_schedule_date |  | datetime | n/a | last schedule run (F9) in P6 |
| stale | la.schedule_state.stale |  | flag | n/a | this server changed the project after the last F9 |
| file | xl.path |  | text | n/a | the .xlsx file written |
| window_from | xl.window.from |  | datetime | n/a | start of the window (the data date) |
| window_to | xl.window.to |  | datetime | n/a | end of the window, excluded |
| window_days | xl.window.days | count | int | n/a | length of the window in calendar days |
| grid_used | xl.grid |  | text | n/a | bar grid written: day or week |
| n_acts | xl.rows.activities | count | int | n/a | activity rows written |
| n_bands | xl.rows.wbs_bands | count | int | n/a | WBS bands written |
| n_cols | xl.rows.grid_columns | count | int | n/a | columns of the bar grid (days or weeks) |
| dd_col | xl.rows.data_date_column |  | text | none | column marked as the data date |
| in_progress | xl.counts.in_progress | count | int | n/a | activities in progress |
| starting | xl.counts.starting | count | int | n/a | not started activities starting in the window |
| finishing | xl.counts.finishing | count | int | n/a | open activities finishing in the window |
| spanning | xl.counts.spanning | count | int | n/a | not started activities starting before and finishing after the window |
| critical | xl.counts.critical | count | int | n/a | critical open activities of the window |
| critical_definition | xl.critical_definition |  | text | n/a | the project's definition of critical |

## Table weeks

The weeks of the window: 7 calendar days each from the window start, the last one cut at the window end.

Rows: xl.weeks, in the order returned, at most 13 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 13 items, add the line: Only the first 13 weeks are shown.
No rows: write 'No week in the window.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Week | week |  | int | n/a |  |
| From | from |  | datetime | n/a |  |
| To (excluded) | to |  | datetime | n/a |  |

## Table critical

Critical open activities of the window, by forecast start, then finish, then Activity ID.

Rows: la.rows, in the order returned, at most 15.
When la.next_offset is not null, add the line: Showing the first <returned> of <total> critical activities. (returned and total of la).
No rows: write 'No critical activity in the window.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Activity | task_code + task_name |  | id_name | n/a |  |
| Status | status_code |  | text | n/a |  |
| Categories | window |  | list | n/a |  |
| Forecast start | fcst_start |  | date | n/a |  |
| Forecast finish | fcst_finish |  | date | n/a |  |
| Total float (d) | total_float_d | d | n1 | n/a |  |

## Table warnings

Warnings of the export, as returned.

Rows: xl.warnings, in the order returned, at most 10 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 10 items, add the line: Only the first 10 warnings are shown.
No rows: write 'No warning.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Warning | (the row itself) |  | text | n/a |  |

## Cross-checks (equal values)

- same data date in the look-ahead and the export: la.data_date = xl.data_date = xl.schedule_state.data_date
- same last F9: la.schedule_state.last_schedule_date = xl.schedule_state.last_schedule_date
- same window start: la.window.from = xl.window.from
- same window end: la.window.to = xl.window.to
- critical activities listed = critical count of the export: la.total = xl.counts.critical
- same definition of critical: la.critical_definition = xl.critical_definition
