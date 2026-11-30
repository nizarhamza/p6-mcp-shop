# Logic trace of CON-HV-1030 - 63 kV GIS erection

Project DEMO-SS225. Data date 2026-10-26, last schedule run (F9) 2026-10-26 17:30. Every date and float comes from that run; this trace changed nothing in the database.

## The activity

- CON-HV-1030 - 63 kV GIS erection: type TT_Task, status TK_NotStart, WBS HV Equipment Installation, calendar DEMO 5-Day Workweek 8h.
- Actual start: not started.
- No constraint.
- Early start 2027-04-02, early finish 2027-05-14; late start 2027-04-30, late finish 2027-06-14.
- Remaining duration 30.0 d, total float 20.0 d, free float 0.0 d; on the longest path: N.
- Predecessors: 3; successors: 2. Lag days are converted on the predecessor calendar.

## Predecessors

| Predecessor | Project | Type | Lag (d) |
|-|-|-|-|
| CON-BLD-1020 - GIS building finishing and overhead crane | DEMO-SS225 | FS | 0.0 |
| CON-HV-1010 - 225 kV GIS erection | DEMO-SS225 | SS | 10.0 |
| PRC-GIS63-1060 - 63 kV GIS - shipping and delivery to site | DEMO-SS225 | FS | 0.0 |

## Successors

| Successor | Project | Type | Lag (d) |
|-|-|-|-|
| COM-PRE-1010 - 63 kV GIS high-voltage test | DEMO-SS225 | FS | 0.0 |
| MS-1060 - Mechanical completion | DEMO-SS225 | FS | 0.0 |

## What drives its early dates

A predecessor drives when its link has no gap on the early dates of the last F9 (completed predecessors are left out). Level 0 is the activity; each row names the activity it drives.

| Level | Activity | Early start | Early finish | Total float (d) | Drives | Link | Lag (d) |
|-|-|-|-|-|-|-|-|
| 0 | CON-HV-1030 - 63 kV GIS erection | 2027-04-02 | 2027-05-14 | 20.0 | n/a | n/a | n/a |
| 1 | CON-HV-1010 - 225 kV GIS erection | 2027-03-18 | 2027-05-07 | -5.0 | CON-HV-1030 - 63 kV GIS erection | SS | 10.0 |
| 2 | MS-1030 - 225 kV GIS delivered to site | 2027-03-17 | 2027-03-17 | -5.0 | CON-HV-1010 - 225 kV GIS erection | FS | 0.0 |
| 3 | PRC-GIS225-1060 - 225 kV GIS - shipping and delivery to site | 2027-02-04 | 2027-03-17 | -5.0 | MS-1030 - 225 kV GIS delivered to site | FS | 0.0 |
| 4 | PRC-GIS225-1050 - 225 kV GIS - factory acceptance test | 2027-01-28 | 2027-02-03 | -5.0 | PRC-GIS225-1060 - 225 kV GIS - shipping and delivery to site | FS | 0.0 |
| 5 | PRC-GIS225-1040 - 225 kV GIS - manufacturing | 2026-10-26 | 2027-01-27 | -5.0 | PRC-GIS225-1050 - 225 kV GIS - factory acceptance test | FS | 0.0 |

Each driving chain starts from:

| Activity | Starts from | Date |
|-|-|-|
| PRC-GIS225-1040 - 225 kV GIS - manufacturing | data_date | 2026-10-26 |

## What sets its late dates

Late gap of each successor link (0 = the link sets the late dates of CON-HV-1030):

| Successor | Type | Lag (d) | Late gap (d) |
|-|-|-|-|
| MS-1060 - Mechanical completion | FS | 0.0 | 0.0 |
| COM-PRE-1010 - 63 kV GIS high-voltage test | FS | 0.0 | 5.0 |

The chain of successors that set the late dates, up to the source:

| Level | Activity | Late start | Late finish | Total float (d) | Controlled by | Link | Lag (d) |
|-|-|-|-|-|-|-|-|
| 0 | CON-HV-1030 - 63 kV GIS erection | 2027-04-30 | 2027-06-14 | 20.0 | MS-1060 - Mechanical completion | FS | 0.0 |
| 1 | MS-1060 - Mechanical completion | 2027-06-14 | 2027-06-14 | -36.0 | COM-ENR-1000 - Energization procedure approval | SS | 0.0 |
| 2 | COM-ENR-1000 - Energization procedure approval | 2027-06-15 | 2027-06-28 | -36.0 | MS-1070 - Ready for energization | FS | 0.0 |
| 3 | MS-1070 - Ready for energization | 2027-06-28 | 2027-06-28 | -36.0 | COM-ENR-1010 - Back-energization of the 225 kV GIS | FS | 0.0 |
| 4 | COM-ENR-1010 - Back-energization of the 225 kV GIS | 2027-06-29 | 2027-06-30 | -36.0 | MS-1080 - First energization 225 kV | FS | 0.0 |
| 5 | MS-1080 - First energization 225 kV | 2027-06-30 | 2027-06-30 | -36.0 | COM-ENR-1020 - Energization of transformer TR1 | FS | 0.0 |
| 6 | COM-ENR-1020 - Energization of transformer TR1 | 2027-07-01 | 2027-07-01 | -36.0 | COM-ENR-1030 - Energization of transformer TR2 | FS | 0.0 |
| 7 | COM-ENR-1030 - Energization of transformer TR2 | 2027-07-02 | 2027-07-02 | -36.0 | COM-ENR-1040 - On-load tests and protection stability checks | FS | 0.0 |
| 8 | COM-ENR-1040 - On-load tests and protection stability checks | 2027-07-05 | 2027-07-09 | -36.0 | COM-ENR-1050 - Trial operation | FS | 0.0 |
| 9 | COM-ENR-1050 - Trial operation | 2027-07-12 | 2027-08-09 | -36.0 | COM-HO-1030 - Provisional acceptance inspection | FS | 0.0 |
| 9 | COM-HO-1000 - Punch list closure | 2027-07-12 | 2027-08-02 | -36.0 | COM-HO-1010 - As-built documentation | SS | 5.0 |
| 10 | COM-HO-1010 - As-built documentation | 2027-07-20 | 2027-08-16 | -36.0 | MS-1100 - Project completion | FS | 0.0 |
| 10 | COM-HO-1030 - Provisional acceptance inspection | 2027-08-10 | 2027-08-16 | -36.0 | MS-1090 - Provisional acceptance | FS | 0.0 |
| 11 | MS-1090 - Provisional acceptance | 2027-08-16 | 2027-08-16 | -36.0 | MS-1100 - Project completion | FS | 0.0 |
| 11 | MS-1100 - Project completion | 2027-08-16 | 2027-08-16 | -36.0 | source |  |  |

## Where its float comes from

Origin of the late dates: project_must_finish, at MS-1100 - Project completion, date 2027-08-16. Project must finish by 2027-08-16; project finish of the last F9 2027-10-05.

Total float 20.0 d of CON-HV-1030 comes from the project must finish date 2027-08-16 17:00:00, through CON-HV-1030 FS 0 d -> MS-1060 SS 0 d -> COM-ENR-1000 FS 0 d -> MS-1070 FS 0 d -> COM-ENR-1010 FS 0 d -> MS-1080 FS 0 d -> COM-ENR-1020 FS 0 d -> COM-ENR-1030 FS 0 d -> COM-ENR-1040 FS 0 d -> COM-ENR-1050 FS 0 d -> COM-HO-1030 FS 0 d -> MS-1090 FS 0 d -> MS-1100 ....

## Next step

This trace only reads. To change what drives this activity or where its float comes from, change the logic, durations or constraints in P6 (or ask the AI for a relationship edit: a dry run first, applied only after your explicit yes), then reschedule the project in P6 (F9) and trace it again.
