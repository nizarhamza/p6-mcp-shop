# Fragnet insert into DEMO-SS225 (dry run)

Data date 2026-10-26, last schedule run (F9) 2026-10-26 17:30. Nothing was written: this is a dry run. The fragnet is written only after your explicit yes.

## What the fragnet does (engine, in memory)

Project finish 2027-10-05 without the fragnet, 2027-10-13 with it: a delay of 6.0 working days of the project calendar (8.0 calendar days). The fragnet drives the project finish: yes.

| Activity | Type | Duration (d) | WBS | Early start | Early finish | Total float (d) | Predecessors | Successors |
|-|-|-|-|-|-|-|-|-|
| TIA-1000 - 225 kV GIS rework after a failed factory test | TT_Task | 30.0 | DEMO-SS225 | 2027-02-04 | 2027-03-17 | -42.0 | PRC-GIS225-1050 | TIA-1010 |
| TIA-1010 - 225 kV GIS repeat factory acceptance test | TT_Task | 5.0 | DEMO-SS225 | 2027-03-18 | 2027-03-24 | -42.0 | TIA-1000 | TIA-1020 |
| TIA-1020 - 225 kV GIS factory test passed | TT_FinMile | 0.0 | DEMO-SS225 | 2027-03-24 | 2027-03-24 | -42.0 | TIA-1010 | PRC-GIS225-1060 |

## What will be written

| To write |
|-|
| Add 3 activities to DEMO-SS225 |
|   Add TIA-1000 '225 kV GIS rework after a failed factory test' (Task Dependent, 30 d, WBS DEMO-SS225, calendar DEMO 5-Day Workweek 8h) task_id 843 |
|   Add TIA-1010 '225 kV GIS repeat factory acceptance test' (Task Dependent, 5 d, WBS DEMO-SS225, calendar DEMO 5-Day Workweek 8h) task_id 844 |
|   Add TIA-1020 '225 kV GIS factory test passed' (Finish Milestone, 0 d, WBS DEMO-SS225, calendar DEMO 5-Day Workweek 8h) task_id 845 |
|   Add FS PRC-GIS225-1050 -> TIA-1000, lag 0 d = 0 h (predecessor calendar) (task_pred_id 1298) |
|   Add FS TIA-1000 -> TIA-1010, lag 0 d = 0 h (predecessor calendar) (task_pred_id 1299) |
|   Add FS TIA-1010 -> TIA-1020, lag 0 d = 0 h (predecessor calendar) (task_pred_id 1300) |
|   Add FS TIA-1020 -> PRC-GIS225-1060, lag 2 d = 16 h (predecessor calendar) (task_pred_id 1301) |
| New activities are placed at the data date (planned, early and remaining dates = data date + duration on their calendar; late dates and float empty) until P6 schedules them: press F9. |

No reason to refuse.

The new activities are Not Started; their dates sit at the data date 2026-10-26 until F9 in P6, which schedules them as analysed above.

## Question

Write this fragnet into DEMO-SS225? Answer yes to write it. To change it, give the new fragnet: the analysis and the dry run run again.
