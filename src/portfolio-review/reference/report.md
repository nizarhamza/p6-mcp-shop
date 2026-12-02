# Portfolio review of EPS {eps}

Projects: {projects} (the EPS and the EPS below it; baselines and template projects left out). Nothing was written to the database.

## At a glance

- Finishing later than their baseline: {late_vs_baseline}. Without a project baseline: {no_baseline}.
- Finishing later than their must finish date: {late_vs_must_finish}.
- With negative float: {negative_float}.
- Behind schedule (SPI below 1): {behind_spi}. Over cost (CPI below 1): {cpi_below_1}.
- Changed after their last F9: {stale}.
- Relationships with projects outside this EPS: {links_in} in, {links_out} out.

Latest against its baseline: {worst_project} ({worst_wd} working days of its project calendar). Lowest float: {lowest_project} ({lowest_float} days).

## Projects

[table: projects]

Variance and Vs must finish: scheduled finish minus the baseline's or the must finish date, in working days of each project's calendar (positive = later). % complete is by units when the project has units, else by duration (Basis). SPI is n/a without a project baseline, CPI without costs.

## Notes

[table: notes]

## Follow-up

[if: late_vs_baseline]
- Late against the baseline: run the baseline-variance skill on each late project to see what moved its finish.
[end if]
[if: negative_float]
- Negative float: run the float-near-critical skill on those projects, and the schedule-quality-audit skill to check their logic and constraints.
[end if]
[if: no_baseline]
- Without a baseline: assign a project baseline in P6 (Project > Assign Baselines) to measure finish variance and SPI.
[end if]
[if: stale]
- Changed after the last F9: open P6 and press F9 in those projects before trusting their dates and float.
[end if]
[if: links_in]
- Relationships come in from projects outside this EPS: their dates can move these projects.
[end if]
