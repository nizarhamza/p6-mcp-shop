# Schedule quality audit of DEMO-SS225

Data date 2026-10-26, last schedule run (F9) 2026-10-26 17:30. Every figure comes from the last F9 in P6; this audit changed nothing in the database.

## Score

- Checks passed: 6 of 13 evaluated (46.2%); failed: 7; not evaluated: 3.
- Weighted score: 70.5 points out of 100, grade C. Engine match rate with the last F9: 1.00.
- Thresholds: DCMA defaults. Baseline of missed tasks and BEI: DEMO-SS225_BL.
- Open activities: 75 (not completed, LOE and WBS summary left out).

Weighted score: each check below earns its weight when it passes, half when it fails within its warn band (an at most check up to twice its threshold, an at least check down to 0.9 times it; no band at a zero threshold) and nothing when it fails; a check not evaluated is left out, and the points are the earned weight out of the weight of the evaluated checks. Grades: A from 90 points, B from 80, C from 70, D from 55, F below.

| Check | Weight | Status | Earned |
|-|-|-|-|
| logic_density | 20 | pass | 20.0 |
| logic | 20 | pass | 20.0 |
| critical_path_test | 15 | pass | 15.0 |
| negative_float | 15 | fail | 0.0 |
| high_float | 10 | fail | 0.0 |
| hard_constraints | 10 | pass | 10.0 |
| high_duration | 5 | pass | 5.0 |
| leads | 5 | pass | 5.0 |
| lags | 5 | fail | 0.0 |
| fs_links | 5 | warn | 2.5 |

## DCMA checks

Count and Out of: open activities (logic, hard_constraints, high_float, negative_float), open TT_Task and TT_Rsrc activities (high_duration, resources), links whose successor is open (leads, lags, long_lags, fs_links), all activities (invalid_dates), baseline activities due by the data date (missed_tasks; bei counts the completed activities out of them), constraint dates plus the must finish date (key_dates). LOE and WBS summary activities are always left out. Pass: % at most the threshold, except fs_links (at least); logic_density, cpli and bei compare their Value (at least the threshold). logic_density is links whose successor is open per open activity; it counts in the weighted score only, not in the checks passed above. key_dates is information only.

| Check | Count | Out of | % | Value | Threshold | Pass |
|-|-|-|-|-|-|-|
| logic | 0 | 75 | 0.0% | n/a | 5.00 | yes |
| logic_density | 145 | 75 | n/a | 1.93 | 1.50 | yes |
| leads | 0 | 145 | 0.0% | n/a | 0.00 | yes |
| lags | 15 | 145 | 10.3% | n/a | 5.00 | no |
| long_lags | 0 | 145 | 0.0% | n/a | none | not evaluated |
| fs_links | 130 | 145 | 89.7% | n/a | 90.00 | no |
| hard_constraints | 0 | 75 | 0.0% | n/a | 5.00 | yes |
| high_float | 28 | 75 | 37.3% | n/a | 5.00 | no |
| negative_float | 37 | 75 | 49.3% | n/a | 0.00 | no |
| high_duration | 2 | 67 | 3.0% | n/a | 5.00 | yes |
| invalid_dates | 0 | 214 | 0.0% | n/a | 0.00 | yes |
| resources | 13 | 67 | 19.4% | n/a | none | not evaluated |
| missed_tasks | 134 | 149 | 89.9% | n/a | 5.00 | no |
| critical_path_test | n/a | n/a | n/a | n/a | none | yes |
| cpli | n/a | n/a | n/a | 0.85 | 0.95 | no |
| bei | 139 | 149 | 93.3% | 0.93 | 0.95 | no |
| key_dates | 1 | 1 | 100.0% | n/a | none | not evaluated |

Critical path test: PRC-TR-1040 - Power transformers 225/63 kV - manufacturing, the earliest most critical open task, is delayed in this server's CPM engine; the test passes when the project finish moves about as much as that activity's own finish.

## Trend since the previous audit

No trend: there is no earlier audit of this project in this database. This run saved a snapshot; the next audit is compared with it.

## Dangling ends

Dangling ends: 0, open starts (driven only by FF or SF predecessors) plus open finishes (driving only SS or SF successors); an activity with both counts twice.

No dangling start or finish.

## Redundant links

35 links are candidates for removal. Removing all of them would leave 12 open activities without a predecessor or a successor.

| Predecessor | Successor | Type | Lag (d) | Categories | Drives |
|-|-|-|-|-|-|
| ENG-SEC-1140 - Protection relay settings - revise and issue for construction | COM-ENR-1000 - Energization procedure approval | FS | 0.0 | completed_predecessor | no |
| ENG-SEC-1140 - Protection relay settings - revise and issue for construction | COM-PRE-1050 - Protection relay secondary injection tests | FS | 0.0 | completed_predecessor | no |
| CON-FDN-1000 - GIS building foundations | CON-BLD-1000 - GIS building structure | FS | 5.0 | completed_predecessor | yes |
| CON-BLD-1030 - Control building structure | CON-BLD-1040 - Control building finishing | FS | 0.0 | completed_predecessor | yes |
| CON-FDN-1040 - Gantry and outdoor equipment foundations | CON-BLD-1060 - Internal roads and gravel surfacing | FS | 0.0 | completed_predecessor | yes |
| CON-FDN-1050 - Cable trench construction | CON-BLD-1060 - Internal roads and gravel surfacing | FS | 0.0 | completed_predecessor | yes |
| CON-SITE-1040 - Drainage and oil separator | CON-BLD-1060 - Internal roads and gravel surfacing | FS | 0.0 | completed_predecessor | yes |
| CON-FDN-1050 - Cable trench construction | CON-CBL-1000 - Control cable laying | FS | 0.0 | completed_predecessor | no |
| CON-FDN-1050 - Cable trench construction | CON-CBL-1020 - LV power cabling | FS | 0.0 | completed_predecessor | no |
| CON-FDN-1040 - Gantry and outdoor equipment foundations | CON-HV-1000 - Gantry steel structures and busbars | FS | 0.0 | completed_predecessor | no |
| CON-FDN-1020 - Transformer TR1 foundation and oil pit | CON-HV-1040 - Power transformer TR1 installation and oil filling | FS | 0.0 | completed_predecessor, transitive | no |
| CON-FDN-1060 - Transformer firewall | CON-HV-1040 - Power transformer TR1 installation and oil filling | FS | 0.0 | completed_predecessor | no |
| CON-FDN-1030 - Transformer TR2 foundation and oil pit | CON-HV-1050 - Power transformer TR2 installation and oil filling | FS | 0.0 | completed_predecessor | no |
| CON-FDN-1050 - Cable trench construction | CON-HV-1060 - 225 kV cable laying | FS | 0.0 | completed_predecessor | no |
| PRC-MVS-1060 - MV switchgear - shipping and delivery to site | CON-SEC-1000 - MV switchgear installation | FS | 0.0 | completed_predecessor | no |

Showing the first 15 of 35 candidate links.

## Float profile

Total float of the open activities from -36.0 d to 143.0 d; negative: 37; critical: 40 (project setting CT_TotFloat: total float <= 0 h (critical_drtn_hr_cnt)).

| Range (d) | Total float | Total float % | Free float | Free float % |
|-|-|-|-|-|
| < -20 | 27 | 36.0% | 1 | 1.3% |
| [-20, -10) | 0 | 0.0% | 0 | 0.0% |
| [-10, -5) | 0 | 0.0% | 0 | 0.0% |
| [-5, 0) | 10 | 13.3% | 0 | 0.0% |
| = 0 | 3 | 4.0% | 54 | 72.0% |
| (0, 5] | 0 | 0.0% | 1 | 1.3% |
| (5, 10] | 1 | 1.3% | 1 | 1.3% |
| (10, 20] | 2 | 2.7% | 2 | 2.7% |
| (20, 44] | 4 | 5.3% | 5 | 6.7% |
| > 44 | 28 | 37.3% | 11 | 14.7% |

## Calendars

The calendars the project uses (project, activity and resource calendars, and their base calendars) checked over data date 2026-10-26 to scheduled finish 2027-10-05. Findings: 8. Holiday gaps are project_holiday_worked (a holiday of the project calendar that another calendar works) and holiday_not_in_project (the reverse); work_week_differs is a work week other than the project calendar's; day_hours_stale is an hours per day that does not match the work week (durations and float in days use it).

| Calendar check | Findings |
|-|-|
| calendar_missing | 0 |
| unreadable | 0 |
| base_missing | 0 |
| no_working_time | 0 |
| rsrc_dep_no_calendar | 0 |
| project_holiday_worked | 6 |
| holiday_not_in_project | 0 |
| no_exceptions_in_year | 1 |
| day_hours_stale | 1 |
| week_hours_stale | 0 |
| work_week_differs | 0 |

| Finding | Calendar | Date | Detail |
|-|-|-|-|
| project_holiday_worked | DEMO site resources 5-Day | 2027-01-01 | Fri 2027-01-01 is a holiday of the project calendar 'DEMO 5-Day Workweek 8h'; this calendar works 8 h that day. |
| project_holiday_worked | DEMO site resources 5-Day | 2027-03-29 | Mon 2027-03-29 is a holiday of the project calendar 'DEMO 5-Day Workweek 8h'; this calendar works 8 h that day. |
| project_holiday_worked | DEMO site resources 5-Day | 2027-05-06 | Thu 2027-05-06 is a holiday of the project calendar 'DEMO 5-Day Workweek 8h'; this calendar works 8 h that day. |
| project_holiday_worked | DEMO site resources 5-Day | 2027-05-17 | Mon 2027-05-17 is a holiday of the project calendar 'DEMO 5-Day Workweek 8h'; this calendar works 8 h that day. |
| project_holiday_worked | DEMO site resources 5-Day | 2027-07-14 | Wed 2027-07-14 is a holiday of the project calendar 'DEMO 5-Day Workweek 8h'; this calendar works 8 h that day. |
| project_holiday_worked | DEMO site resources 5-Day | 2027-11-11 | Thu 2027-11-11 is a holiday of the project calendar 'DEMO 5-Day Workweek 8h'; this calendar works 8 h that day. |
| no_exceptions_in_year | DEMO site resources 5-Day | n/a | No exception date (holiday or changed hours) in 2027. |
| day_hours_stale | DEMO site resources 5-Day | n/a | Hours per day is 10 but the work days have 8 h (average 8 h): durations and float in days use the stored value. |

## Proposed fixes

Proposals only: nothing was changed. A fix is applied by the user in P6, or through a dry run that the user reads and confirms; then the project is rescheduled (F9) and audited again.

- Negative float: 37 open activities, down to -36.0 d. Recover the driving path (logic, durations, resources) or review the date it is measured against. Never delete a constraint only to clear negative float.
  Total float -36.0 d of COM-ENR-1000 comes from the project must finish date 2027-08-16 17:00:00, through COM-ENR-1000 FS 0 d -> MS-1070 FS 0 d -> COM-ENR-1010 FS 0 d -> MS-1080 FS 0 d -> COM-ENR-1020 FS 0 d -> COM-ENR-1030 FS 0 d -> COM-ENR-1040 FS 0 d -> COM-ENR-1050 FS 0 d -> COM-HO-1030 FS 0 d -> MS-1090 FS 0 d -> MS-1100.
- Missed tasks: 134 activities due by the baseline finished late or not at all. Re-plan their remaining work and its logic.
- High float: 28 open activities above the limit. Check their successors: a missing link gives float that is not real.
  Total float 143.0 d of CON-SEC-1010 comes from the project must finish date 2027-08-16 17:00:00, through CON-SEC-1010 FS 0 d -> MS-1060 SS 0 d -> COM-ENR-1000 FS 0 d -> MS-1070 FS 0 d -> COM-ENR-1010 FS 0 d -> MS-1080 FS 0 d -> COM-ENR-1020 FS 0 d -> COM-ENR-1030 FS 0 d -> COM-ENR-1040 FS 0 d -> COM-ENR-1050 FS 0 d -> COM-HO-1030 FS 0 d -> MS-1090 FS 0 d -> MS-1100 ....
- Lags: 15 links with a positive lag. Replace a lag that stands for work (delivery, curing, review) by an activity.
- Relationship types: do not convert SS or FF ties to FS only to pass fs_links: a link type follows how the work overlaps.
- Calendars (findings: 8): give the calendars the holidays and work week the work really follows (most often the project calendar's), and set the hours per day of a calendar to its work week; then reschedule (F9).
- Redundant links: 35 candidates. Remove only a link that does not drive (Drives no), and check the activities it would leave without logic.
