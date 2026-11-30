# Fields of Monthly progress report

Generated from reference/spec.json by the catalog build. Each slot of reference/report.md is copied from one field of one call; write it in its format, never compute it.

## Calls

1. sum = p6_project_summary(project="{project}", baseline="{baseline}"): progress %, baseline, finish, cost earned value, schedule state.
2. pc = p6_progress_curve(project="{project}", period="month", baseline="{baseline}"): monthly S-curve: baseline, planned, actual and earned units, SPI to date. If this call returns an error, keep its message as pc.error (its other fields are null).
3. ms = p6_milestones(project="{project}", baseline="{baseline}", limit=30): every milestone against the baseline, with counts.
4. cp = p6_critical_path(project="{project}", fields=["task_name", "status_code", "early_start_date", "early_end_date", "rem_dur_d", "total_float_d"], limit=15): critical open activities and the critical definition.
5. t = p6_trend(projects=["{updates}"], limit=20): the trend across the updates given (skipped when updates is empty). In projects=[...], write one list item per value of the argument updates (values separated by commas: "A,B" gives "A", "B"); leave projects out when it is empty. Make this call only when <updates> is given; when it is empty, skip it (its fields are null).
Leave out an argument whose value is empty (baseline, updates).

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
- {baseline}: Project ID of the baseline (empty: the project baseline), as given
- {updates}: Project IDs of the earlier updates and this one, separated by commas, for the trend section (empty: no trend), as given

## Units

- wd: working days of each activity's calendar
- wd proj: working days of the project calendar
- cd: calendar days
- d: days of each activity's calendar (hours / hours per day)
- h: hours
- cost: cost in the database currency
- %: percent
- count: a count

## Slots

| Slot | Field (call.path) | Unit | Format | None | Meaning |
|-|-|-|-|-|-|
| data_date | sum.schedule_state.data_date |  | date | n/a | data date |
| last_f9 | sum.schedule_state.last_schedule_date |  | datetime | n/a | last F9 in P6 |
| stale | sum.schedule_state.stale |  | flag | n/a | changed by this server after the last F9 |
| bl_used | sum.baseline.used |  | text | n/a | baseline used (null: none) |
| units_pct | sum.percent_complete.units | % | pct1 | n/a | actual / at completion units (P6 units % complete) |
| physical_pct | sum.percent_complete.physical | % | pct1 | n/a | physical % weighted by budget units |
| bl_planned_pct | sum.baseline.planned_units_pct_at_data_date | % | pct1 | n/a | baseline planned / baseline budget units at the data date |
| earned_pct | pc.to_date.earned_pct | % | pct1 | n/a | earned / budget units |
| spi | pc.to_date.spi |  | n2 | n/a | earned / baseline planned |
| currency | sum.cost.currency |  | text | database currency | base currency of the costs |
| cost_cpi | sum.cost.cpi |  | n2 | n/a | CPI: EV / AC |
| cost_spi | sum.cost.spi |  | n2 | n/a | SPI in cost: EV / PV |
| cost_eac | sum.cost.eac | cost | n0 | n/a | EAC by the project's estimate to complete technique |
| cost_vac | sum.cost.vac | cost | n0 | n/a | VAC: BAC - EAC |
| pc_error | pc.error |  | text | n/a | error of pc (null: it worked) |
| scheduled_finish | sum.dates.scheduled_finish |  | date | n/a | scheduled finish |
| must_finish | sum.dates.must_finish_by |  | date | n/a | must finish by |
| vs_must_wd | sum.dates.finish_vs_must_finish_by_wd | wd proj | n1 | n/a | same in working days |
| vs_bl_cd | sum.baseline.finish_variance_cd | cd | n1 | n/a | finish - baseline finish |
| vs_bl_wd | sum.baseline.finish_variance_wd | wd proj | n1 | n/a | same in working days |
| cp_definition | cp.definition |  | text | n/a | critical definition |
| critical | cp.total |  | int | n/a | critical open |
| neg_float | cp.counts.negative_float |  | int | n/a | open, negative float |
| n_milestones | ms.counts.milestones | count | int | n/a | milestones of the project (start and finish milestones) |
| n_completed | ms.counts.completed | count | int | n/a | completed milestones |
| n_open | ms.counts.open | count | int | n/a | milestones not completed |
| n_late | ms.counts.late | count | int | n/a | milestones later than their baseline date |
| n_open_late | ms.counts.open_late | count | int | n/a | open milestones later than their baseline date |
| trend_total | t.total | count | int | n/a | updates in the series |
| trend_first_dd | t.series.first_data_date |  | date | n/a | data date of the first update |
| trend_last_dd | t.series.last_data_date |  | date | n/a | data date of the latest update |
| trend_last_vs_prev | t.rows.-1.finish_variance_previous_wd | wd proj | n1 | n/a | finish of the latest update shown minus the previous update's (positive = later) |

## Table periods

One row per period from the first assignment date; quantities of the period, cumulative % of each curve's budget.

Rows: pc.periods, in the order returned, at most 36 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 36 items, add the line: Only the first 36 periods are shown.
No rows: write 'No period.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Period | period |  | text | n/a |  |
| Baseline (h) | baseline | h | n1 | n/a |  |
| Baseline cum % | baseline_pct | % | pct1 | n/a |  |
| Planned (h) | planned | h | n1 | n/a |  |
| Planned cum % | planned_pct | % | pct1 | n/a |  |
| Actual (h) | actual | h | n1 | n/a |  |
| Actual cum % | actual_pct | % | pct1 | n/a |  |
| Forecast (h) | forecast | h | n1 | n/a |  |
| Forecast cum % | forecast_pct | % | pct1 | n/a |  |

## Table milestones

Every milestone by date then Activity ID.

Rows: ms.rows, in the order returned, at most 30.
When ms.next_offset is not null, add the line: Showing the first <returned> of <total> milestones. (returned and total of ms).
No rows: write 'This project has no milestone.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Milestone | task_code + task_name |  | id_name | n/a |  |
| Type | task_type |  | text | n/a |  |
| Status | status_code |  | text | n/a |  |
| Date | date |  | date | n/a |  |
| Date kind | date_kind |  | text | n/a |  |
| Baseline date | baseline_date |  | date | n/a |  |
| Variance (wd) | variance_wd | wd | n1 | n/a |  |
| Variance (cd) | variance_cd | cd | n1 | n/a |  |
| Vs baseline | vs_baseline |  | text | n/a |  |
| Total float (d) | total_float_d | d | n1 | n/a |  |
| Critical | critical |  | flag | n/a |  |

## Table critical

Rows: cp.rows, in the order returned, at most 15.
When cp.next_offset is not null, add the line: Showing the first <returned> of <total> critical activities. (returned and total of cp).
No rows: write 'No critical open activity.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Activity | task_code + task_name |  | id_name | n/a |  |
| Status | status_code |  | text | n/a |  |
| Early start | early_start_date |  | date | n/a |  |
| Early finish | early_end_date |  | date | n/a |  |
| Remaining (d) | rem_dur_d | d | n1 | n/a |  |
| Total float (d) | total_float_d | d | n1 | n/a |  |

## Table trend

Dates of each update; finish variances in working days of the update's project calendar, positive = later.

Rows: t.rows, in the order returned, at most 20.
When t.next_offset is not null, add the line: Showing the first <returned> of <total> updates. (returned and total of t).
No rows: write 'No update.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| # | update |  | int | n/a |  |
| Update | project |  | text | n/a |  |
| Data date | data_date |  | date | n/a |  |
| Finish | finish |  | date | n/a |  |
| Must finish | must_finish |  | date | n/a |  |
| vs must finish (wd proj) | finish_vs_must_finish_wd | wd proj | n1 | n/a |  |
| vs first (wd proj) | finish_variance_first_wd | wd proj | n1 | n/a |  |
| vs previous (wd proj) | finish_variance_previous_wd | wd proj | n1 | n/a |  |
| vs baseline (wd proj) | baseline_finish_variance_wd | wd proj | n1 | n/a |  |
| Changed after F9 | stale |  | flag | n/a |  |

## Cross-checks (equal values)

- same data date in every call: sum.schedule_state.data_date = ms.schedule_state.data_date = cp.schedule_state.data_date
