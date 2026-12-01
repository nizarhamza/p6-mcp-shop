# Time impact analysis of DEMO-SS225

Data date 2026-10-26, last schedule run (F9) 2026-10-26 17:30. The fragnet below is inserted in memory and the schedule is computed again by this server's CPM engine: nothing is written to the database. Before = the last F9 as stored.

## The fragnet

| Edit as applied |
|-|
| add activity TIA-1000 (TT_Task, 30 d, WBS DEMO-SS225) |
| add activity TIA-1010 (TT_Task, 5 d, WBS DEMO-SS225) |
| add activity TIA-1020 (TT_FinMile, 0 d, WBS DEMO-SS225) |
| add FS PRC-GIS225-1050 -> TIA-1000 lag 0 d |
| add FS TIA-1000 -> TIA-1010 lag 0 d |
| add FS TIA-1010 -> TIA-1020 lag 0 d |
| add FS TIA-1020 -> PRC-GIS225-1060 lag 2 d |

| Activity | Type | Duration (d) | Early start | Early finish | Late finish | Total float (d) | Free float (d) | Critical | Predecessors | Successors |
|-|-|-|-|-|-|-|-|-|-|-|
| TIA-1000 - 225 kV GIS rework after a failed factory test | TT_Task | 30.0 | 2027-02-04 | 2027-03-17 | 2027-01-18 | -42.0 | 0.0 | yes | PRC-GIS225-1050 | TIA-1010 |
| TIA-1010 - 225 kV GIS repeat factory acceptance test | TT_Task | 5.0 | 2027-03-18 | 2027-03-24 | 2027-01-25 | -42.0 | 0.0 | yes | TIA-1000 | TIA-1020 |
| TIA-1020 - 225 kV GIS factory test passed | TT_FinMile | 0.0 | 2027-03-24 | 2027-03-24 | 2027-01-25 | -42.0 | 0.0 | yes | TIA-1010 | PRC-GIS225-1060 |

## Impact

- Project finish: before 2027-10-05, after 2027-10-13; delay 8.0 cd, 6.0 wd of the project calendar (DEMO 5-Day Workweek 8h). Finish activity with the fragnet: MS-1100.
- Milestones: 6 of 8 delayed.

Warning: the fragnet delays the project finish by 6.0 working days.

| Milestone | Before | After | Delay (cd) | Delay (wd proj) |
|-|-|-|-|-|
| MS-1030 - 225 kV GIS delivered to site | 2027-03-17 | 2027-05-11 | 55.0 | 37.0 |
| MS-1070 - Ready for energization | 2027-08-18 | 2027-08-26 | 8.0 | 6.0 |
| MS-1080 - First energization 225 kV | 2027-08-20 | 2027-08-30 | 10.0 | 6.0 |
| MS-1090 - Provisional acceptance | 2027-10-05 | 2027-10-13 | 8.0 | 6.0 |
| MS-1100 - Project completion | 2027-10-05 | 2027-10-13 | 8.0 | 6.0 |
| MS-1060 - Mechanical completion | 2027-08-04 | 2027-08-05 | 1.0 | 1.0 |
| MS-1050 - Civil works complete | 2027-02-03 | 2027-02-03 | 0.0 | 0.0 |
| MS-1040 - Power transformers delivered to site | 2027-06-01 | 2027-06-01 | 0.0 | 0.0 |

## Driving path from the fragnet to the finish

23 activities, from the fragnet to the activities on the project finish: the dates of each one are set by the relationship from the activities listed in Driven by.

| Activity | Fragnet | Early start | Early finish | Total float (d) | Driven by | On the finish |
|-|-|-|-|-|-|-|
| TIA-1000 - 225 kV GIS rework after a failed factory test | yes | 2027-02-04 | 2027-03-17 | -42.0 | PRC-GIS225-1050 | no |
| TIA-1010 - 225 kV GIS repeat factory acceptance test | yes | 2027-03-18 | 2027-03-24 | -42.0 | TIA-1000 | no |
| TIA-1020 - 225 kV GIS factory test passed | yes | 2027-03-24 | 2027-03-24 | -42.0 | TIA-1010 | no |
| PRC-GIS225-1060 - 225 kV GIS - shipping and delivery to site | no | 2027-03-30 | 2027-05-11 | -42.0 | TIA-1020 | no |
| MS-1030 - 225 kV GIS delivered to site | no | 2027-05-11 | 2027-05-11 | -42.0 | PRC-GIS225-1060 | no |
| CON-HV-1010 - 225 kV GIS erection | no | 2027-05-12 | 2027-06-30 | -42.0 | MS-1030 | no |
| CON-CBL-1000 - Control cable laying | no | 2027-05-27 | 2027-07-15 | -42.0 | CON-HV-1010 | no |
| CON-CBL-1010 - Control cable terminations | no | 2027-06-10 | 2027-07-22 | -42.0 | CON-CBL-1000 | no |
| COM-PRE-1050 - Protection relay secondary injection tests | no | 2027-07-23 | 2027-08-12 | -42.0 | CON-CBL-1010 | no |
| COM-PRE-1060 - Control and interlocking functional tests | no | 2027-07-30 | 2027-08-19 | -42.0 | COM-PRE-1050 | no |
| COM-PRE-1070 - SCADA point-to-point tests | no | 2027-08-06 | 2027-08-26 | -42.0 | COM-PRE-1060 | no |
| MS-1070 - Ready for energization | no | 2027-08-26 | 2027-08-26 | -42.0 | COM-PRE-1070 | no |
| COM-ENR-1010 - Back-energization of the 225 kV GIS | no | 2027-08-27 | 2027-08-30 | -42.0 | MS-1070 | no |
| MS-1080 - First energization 225 kV | no | 2027-08-30 | 2027-08-30 | -42.0 | COM-ENR-1010 | no |
| COM-ENR-1020 - Energization of transformer TR1 | no | 2027-08-31 | 2027-08-31 | -42.0 | MS-1080 | no |
| COM-ENR-1030 - Energization of transformer TR2 | no | 2027-09-01 | 2027-09-01 | -42.0 | COM-ENR-1020 | no |
| COM-ENR-1040 - On-load tests and protection stability checks | no | 2027-09-02 | 2027-09-08 | -42.0 | COM-ENR-1030 | no |
| COM-ENR-1050 - Trial operation | no | 2027-09-09 | 2027-10-06 | -42.0 | COM-ENR-1040 | no |
| COM-HO-1000 - Punch list closure | no | 2027-09-09 | 2027-09-29 | -42.0 | COM-ENR-1040 | no |
| COM-HO-1010 - As-built documentation | no | 2027-09-16 | 2027-10-13 | -42.0 | COM-HO-1000 | yes |
| COM-HO-1030 - Provisional acceptance inspection | no | 2027-10-07 | 2027-10-13 | -42.0 | COM-ENR-1050 | yes |
| MS-1090 - Provisional acceptance | no | 2027-10-13 | 2027-10-13 | -42.0 | COM-HO-1030 | yes |
| MS-1100 - Project completion | no | 2027-10-13 | 2027-10-13 | -42.0 | MS-1090, COM-HO-1010 | yes |

## Existing activities

- Critical open activities (total float <= 0 h; open activities, LOE and WBS summary left out): 40 before, 44 after; 4 become critical.
- Activities whose dates or float move: 36.

### Activities that become critical

| Activity | Total float before (d) | Total float after (d) |
|-|-|-|
| COM-PRE-1040 - 225 kV cable sheath and high-voltage tests | 6.0 | -31.0 |
| COM-PRE-1000 - 225 kV GIS high-voltage test | 20.0 | -17.0 |
| CON-HV-1030 - 63 kV GIS erection | 20.0 | -17.0 |
| COM-PRE-1010 - 63 kV GIS high-voltage test | 25.0 | -12.0 |

### Activities that move, largest finish change first

| Activity | Early finish before | Early finish after | Finish change (cd) | Total float before (d) | Total float after (d) |
|-|-|-|-|-|-|
| MS-1030 - 225 kV GIS delivered to site | 2027-03-17 | 2027-05-11 | 55.0 | -5.0 | -42.0 |
| PRC-GIS225-1060 - 225 kV GIS - shipping and delivery to site | 2027-03-17 | 2027-05-11 | 55.0 | -5.0 | -42.0 |
| COM-PRE-1040 - 225 kV cable sheath and high-voltage tests | 2027-06-18 | 2027-08-11 | 54.0 | 6.0 | -31.0 |
| CON-HV-1010 - 225 kV GIS erection | 2027-05-07 | 2027-06-30 | 54.0 | -5.0 | -42.0 |
| CON-HV-1030 - 63 kV GIS erection | 2027-05-14 | 2027-07-07 | 54.0 | 20.0 | -17.0 |
| COM-PRE-1000 - 225 kV GIS high-voltage test | 2027-05-31 | 2027-07-22 | 52.0 | 20.0 | -17.0 |
| COM-PRE-1010 - 63 kV GIS high-voltage test | 2027-05-24 | 2027-07-15 | 52.0 | 25.0 | -12.0 |
| COM-PRE-1050 - Protection relay secondary injection tests | 2027-06-21 | 2027-08-12 | 52.0 | -5.0 | -42.0 |
| COM-PRE-1060 - Control and interlocking functional tests | 2027-06-28 | 2027-08-19 | 52.0 | -5.0 | -42.0 |
| COM-PRE-1070 - SCADA point-to-point tests | 2027-07-05 | 2027-08-26 | 52.0 | -5.0 | -42.0 |

Showing the first 10 of 36 activities that move.

## Assumptions

- Engine match rate with the last F9: 1.00 (trusted: yes). Assumption flags raised: 0.
- DCMA checks failed before: lags, fs_links, high_float, negative_float, missed_tasks, cpli, bei. With the fragnet: lags, fs_links, high_float, negative_float, missed_tasks, cpli, bei. Newly failed: none. No longer failed: none.
- The engine calculates these dates the way P6 would. It does not check that crews, materials or access allow them.

### Open ends

No open end: every fragnet activity has a predecessor and a successor.

## Next step

Nothing was changed in P6: the fragnet exists only in this calculation.

1. Record the fragnet as analysed (the edits above, the data date and the impact) with the delay event, so the analysis can be repeated and reviewed.
2. To put the fragnet into the schedule, work on a copy of the project first: add the activities and their links in P6 (or ask the AI to add them with the MCP tool for new activities when edits are allowed, applied only after a dry run and your explicit yes), reschedule the copy in P6 (F9) and compare its finish with this analysis before changing the live project.
