# Fields of Portfolio review

Generated from reference/spec.json by the catalog build. Each slot of reference/report.md is copied from one field of one call; write it in its format, never compute it.

## Calls

1. pf = p6_portfolio(eps="{eps}", sort="finish_variance", dcma=true, limit=25): one row per project of the EPS and the EPS below it (baselines and templates left out), latest against its baseline first, with the DCMA grade, and the totals of every project.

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

- {eps}: EPS ID whose projects to review, with the EPS below it, as given

## Units

- wd proj: working days of the project calendar
- d: days of each activity's calendar (hours / hours per day)
- %: percent
- count: a count

## Slots

| Slot | Field (call.path) | Unit | Format | None | Meaning |
|-|-|-|-|-|-|
| projects | pf.totals.projects | count | int | n/a | projects of the EPS and the EPS below it, baselines and template projects left out |
| late_vs_baseline | pf.totals.late_vs_baseline | count | int | n/a | projects whose scheduled finish is later than their baseline's finish |
| no_baseline | pf.totals.no_baseline | count | int | n/a | projects without a project baseline (no finish variance, no SPI) |
| late_vs_must_finish | pf.totals.late_vs_must_finish | count | int | n/a | projects whose scheduled finish is later than their must finish by date |
| negative_float | pf.totals.negative_float | count | int | n/a | projects with at least one open activity of negative total float |
| behind_spi | pf.totals.behind_spi | count | int | n/a | projects whose SPI (units) is below 1 |
| cpi_below_1 | pf.totals.cpi_below_1 | count | int | n/a | projects whose CPI is below 1 |
| stale | pf.totals.stale | count | int | n/a | projects changed by this server after their last F9 (dates and float out of date) |
| links_in | pf.totals.links_in | count | int | n/a | relationships from projects outside the list into it |
| links_out | pf.totals.links_out | count | int | n/a | relationships from the list to projects outside it |
| worst_project | pf.totals.worst_finish_variance.project |  | text | none | project whose finish is the latest against its baseline |
| worst_wd | pf.totals.worst_finish_variance.finish_variance_wd | wd proj | n1 | n/a | its finish variance: scheduled finish minus the baseline's, working days of its project calendar (positive = later) |
| lowest_project | pf.totals.lowest_float.project |  | text | none | project with the lowest total float |
| lowest_float | pf.totals.lowest_float.min_float_d | d | n1 | n/a | its lowest total float of an open activity, days of each activity's calendar |

## Table projects

One row per project, latest finish against its baseline first (projects without a baseline last).

Rows: pf.rows, in the order returned, at most 25.
When pf.next_offset is not null, add the line: Showing the first <returned> of <total> projects. (returned and total of pf).
No rows: write 'No project in this EPS.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Project | project + name |  | id_name | n/a |  |
| Data date | data_date |  | date | n/a |  |
| Finish | finish |  | date | n/a |  |
| Baseline finish | baseline_finish |  | date | n/a |  |
| Variance (wd proj) | finish_variance_wd | wd proj | n1 | n/a |  |
| Vs must finish (wd proj) | finish_vs_must_finish_wd | wd proj | n1 | n/a |  |
| Lowest float (d) | min_float_d | d | n1 | n/a |  |
| Negative float | negative_float | count | int | n/a |  |
| Critical | critical | count | int | n/a |  |
| % complete | pct_complete | % | pct1 | n/a |  |
| Basis | pct_basis |  | text | n/a |  |
| SPI | spi |  | n2 | n/a |  |
| CPI | cpi |  | n2 | n/a |  |
| Changed after F9 | stale |  | flag | n/a |  |
| DCMA grade | dcma.grade |  | text | n/a |  |
| DCMA checks failed | dcma.failed |  | list | none |  |

## Table notes

The tool's notes on the portfolio (projects without a baseline, links to other projects).

Rows: pf.notes, in the order returned, at most 10 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 10 items, add the line: Only the first 10 notes are shown.
No rows: write 'No note.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Note | (the row itself) |  | text | n/a |  |

## Cross-checks (equal values)

- the number of projects listed and the totals' count: pf.total = pf.totals.projects
