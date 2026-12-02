# Portfolio review of EPS EPS-DEMO

Projects: 2 (the EPS and the EPS below it; baselines and template projects left out). Nothing was written to the database.

## At a glance

- Finishing later than their baseline: 1. Without a project baseline: 1.
- Finishing later than their must finish date: 1.
- With negative float: 1.
- Behind schedule (SPI below 1): 1. Over cost (CPI below 1): 1.
- Changed after their last F9: 0.
- Relationships with projects outside this EPS: 0 in, 0 out.

Latest against its baseline: DEMO-SS225 (36.0 working days of its project calendar). Lowest float: DEMO-SS225 (-36.0 days).

## Projects

| Project | Data date | Finish | Baseline finish | Variance (wd proj) | Vs must finish (wd proj) | Lowest float (d) | Negative float | Critical | % complete | Basis | SPI | CPI | Changed after F9 | DCMA grade | DCMA checks failed |
|-|-|-|-|-|-|-|-|-|-|-|-|-|-|-|-|
| DEMO-SS225 - 225/63 kV GIS Substation - Demo Project | 2026-10-26 | 2027-10-05 | 2027-08-16 | 36.0 | 36.0 | -36.0 | 37 | 40 | 49.7% | units | 0.85 | 0.84 | no | C | lags, fs_links, high_float, negative_float, missed_tasks, cpli, bei |
| DEMO-A - Demo project A | 2026-03-02 | 2026-05-25 | n/a | n/a | n/a | 0.0 | 0 | 5 | 13.3% | duration | n/a | n/a | no | B | none |

Variance and Vs must finish: scheduled finish minus the baseline's or the must finish date, in working days of each project's calendar (positive = later). % complete is by units when the project has units, else by duration (Basis). SPI is n/a without a project baseline, CPI without costs.

## Notes

| Note |
|-|
| 1 of 2 projects have no project baseline: their finish variance and SPI are null (set one in P6). |

## Follow-up

- Late against the baseline: run the baseline-variance skill on each late project to see what moved its finish.
- Negative float: run the float-near-critical skill on those projects, and the schedule-quality-audit skill to check their logic and constraints.
- Without a baseline: assign a project baseline in P6 (Project > Assign Baselines) to measure finish variance and SPI.
