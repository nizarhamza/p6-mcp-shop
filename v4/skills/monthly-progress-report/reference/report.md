# Monthly progress report of {project}

Data date {data_date}, last schedule run (F9) {last_f9}. Baseline used: {bl_used}. Read only: nothing was written to the database.

[if: stale]
Warning: {project} was changed by this server after its last F9: its dates, float and progress curve are out of date until it is rescheduled in P6 (F9).
[end if]

## Progress

- Units % complete {units_pct}; physical % complete {physical_pct}.
- Earned {earned_pct} of the budget units against {bl_planned_pct} planned by the baseline at the data date; SPI (units) {spi}.
- Cost ({currency}): CPI {cost_cpi}, SPI {cost_spi}, EAC {cost_eac}, VAC {cost_vac}.

[if: pc_error]
No S-curve: {pc_error}
[end if]

## Finish

Scheduled finish {scheduled_finish}; must finish by {must_finish} ({vs_must_wd} working days of the project calendar, positive = later). Against the baseline finish: {vs_bl_cd} calendar days, {vs_bl_wd} working days of the project calendar (positive = later).

## Monthly S-curve

[table: periods]

## Milestones

Milestones {n_milestones}: completed {n_completed}, open {n_open}; later than their baseline date {n_late}, of which open {n_open_late}.

[table: milestones]

## Critical path

Critical definition: {cp_definition}. Critical open activities {critical}; open activities with negative float {neg_float}.

[table: critical]

[if: trend_total]
## Trend across the updates

Updates {trend_total}, data dates {trend_first_dd} to {trend_last_dd}. Finish of the latest update against the previous one: {trend_last_vs_prev} working days of the project calendar (positive = later).

[table: trend]
[end if]
