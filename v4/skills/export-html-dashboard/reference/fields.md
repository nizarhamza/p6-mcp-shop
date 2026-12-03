# Fields of HTML dashboard

Generated from reference/spec.json by the catalog build. Each slot of reference/report.md is copied from one field of one call; write it in its format, never compute it.

## Calls

1. sum = p6_project_summary(project="{project}", baseline="{baseline}"): data date, last F9, schedule state and the baseline used, before the file is written.
2. dash = p6_export_html_dashboard(project="{project}", path="{path}", baseline="{baseline}", weight="{weight}"): writes the page (never the database): headline figures as the page shows them, counts, notes, warnings.
Leave out an argument whose value is empty (baseline).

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
- A null value is written as the slot's or column's none text (n/a unless stated).
- [if: slot] is true for true, a number other than 0, a text or list that is not empty.

## Arguments

- {project}: Project ID as shown in P6, as given
- {path}: Full path of the .html file to write, as given
- {baseline}: Project ID of the baseline (empty = the project baseline), as given
- {weight}: What the progress percentages weigh: auto (budgeted units, else cost), units, cost, duration, equal or resource:<Resource ID>, as given

## Units

- wd proj: working days of the project calendar
- cost: cost in the database currency
- %: percent
- count: a count

## Slots

| Slot | Field (call.path) | Unit | Format | None | Meaning |
|-|-|-|-|-|-|
| data_date | sum.schedule_state.data_date |  | date | n/a | data date of the project |
| last_f9 | sum.schedule_state.last_schedule_date |  | datetime | n/a | last schedule run (F9) in P6 |
| stale | sum.schedule_state.stale |  | flag | n/a | this server changed the project after the last F9 |
| bl_used | sum.baseline.used |  | text | none | Project ID of the baseline used (baseline= else the project baseline) |
| file | dash.path |  | text | n/a | the .html file written |
| weight_used | dash.weight |  | text | n/a | what the progress percentages weigh |
| planned_pct | dash.headline.planned_pct | % | pct1 | n/a | baseline planned % complete at the data date |
| earned_pct | dash.headline.earned_pct | % | pct1 | n/a | earned % complete at the data date |
| spi | dash.headline.spi |  | n2 | n/a | schedule performance index (earned / planned) |
| fc_finish | dash.headline.forecast_finish |  | date | n/a | forecast finish of the project |
| bl_finish | dash.headline.baseline_finish |  | date | n/a | finish of the baseline |
| finish_wd | dash.headline.finish_variance_wd | wd proj | n1 | n/a | forecast finish against the baseline finish (later is positive) |
| must_finish | dash.headline.must_finish |  | date | n/a | must finish by date of the project |
| must_wd | dash.headline.must_finish_variance_wd | wd proj | n1 | n/a | forecast finish against the must finish by date (later is positive) |
| currency | dash.headline.cost.currency |  | text | n/a | currency of the cost figures (null when the project has no cost) |
| bac | dash.headline.cost.bac | cost | n0 | n/a | budget at completion |
| cpi | dash.headline.cost.cpi |  | n2 | n/a | cost performance index (earned value / actual cost) |
| eac | dash.headline.cost.eac | cost | n0 | n/a | estimate at completion |
| n_acts | dash.counts.activities | count | int | n/a | activities on the page |
| n_wbs | dash.counts.wbs | count | int | n/a | WBS nodes on the page |
| n_links | dash.counts.relationships | count | int | n/a | relationships on the page |
| n_codes | dash.counts.code_types | count | int | n/a | activity code types to filter on |
| n_rsrc | dash.counts.resources | count | int | n/a | resources on the page |

## Table notes

Notes of the page (the baseline chosen, data limits), as returned.

Rows: dash.notes, in the order returned, at most 20.
When the list holds more than 20 items, add the line: Only the first 20 notes are shown.
No rows: write 'No note.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Note | (the row itself) |  | text | n/a |  |

## Table warnings

Warnings of the export, as returned.

Rows: dash.warnings, in the order returned, at most 20.
When the list holds more than 20 items, add the line: Only the first 20 warnings are shown.
No rows: write 'No warning.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Warning | (the row itself) |  | text | n/a |  |

## Cross-checks (equal values)

- same data date in the summary and the export: sum.schedule_state.data_date = dash.schedule_state.data_date
- same last F9 in the summary and the export: sum.schedule_state.last_schedule_date = dash.schedule_state.last_schedule_date
- same baseline in the summary and the export: sum.baseline.used = dash.baseline
