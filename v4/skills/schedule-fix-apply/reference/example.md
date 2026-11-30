# Logic fixes for DEMO-SS225 (dry run)

Data date 2026-10-26, last schedule run (F9) 2026-10-26 17:30. Nothing was written: these are dry runs. The fixes are applied only after your explicit yes.

## Dangling ends

Open starts 0, open finishes 1; with a suggested link: 1. A suggestion is the missing half of a ladder (SS with FF), else an FS from or to the closest activity of the same WBS.

| Open | Activity | Suggested predecessor | Suggested successor | Type | Lag (d) |
|-|-|-|-|-|-|
| finish | COM-ENR-1000 - Energization procedure approval | COM-ENR-1000 | MS-1070 | FF | 0.0 |

## Redundant links

Redundant links: 5 (transitive 5, duplicate 0, marked deleted 0). A link that drives its successor is never removed here, nor one whose removal would leave an open activity without a predecessor or a successor.

| Predecessor | Successor | Type | Lag (d) | Categories | Drives |
|-|-|-|-|-|-|
| CON-HV-1040 - Power transformer TR1 installation and oil filling | COM-PRE-1020 - Power transformer TR1 tests | FS | 0.0 | transitive | no |
| CON-HV-1050 - Power transformer TR2 installation and oil filling | COM-PRE-1030 - Power transformer TR2 tests | FS | 0.0 | transitive | no |
| CON-SEC-1020 - LV AC/DC boards, batteries and chargers installation | COM-PRE-1090 - Auxiliary systems tests (AC/DC, batteries) | FS | 0.0 | transitive | no |
| CON-FDN-1020 - Transformer TR1 foundation and oil pit | CON-HV-1040 - Power transformer TR1 installation and oil filling | FS | 0.0 | transitive | no |
| CON-HV-1050 - Power transformer TR2 installation and oil filling | MS-1060 - Mechanical completion | FS | 0.0 | transitive | no |

## Links to add

| Would add | Refused because |
|-|-|
| Add FF COM-ENR-1000 -> MS-1070, lag 0 d = 0 h (predecessor calendar) (task_pred_id 1298) |  |

## Links to remove

| Would remove | Refused because |
|-|-|
| Delete FS CON-HV-1040 -> COM-PRE-1020 |  |
| Delete FS CON-HV-1050 -> COM-PRE-1030 |  |
| Delete FS CON-SEC-1020 -> COM-PRE-1090 |  |
| Delete FS CON-FDN-1020 -> CON-HV-1040 |  |
| Delete FS CON-HV-1050 -> MS-1060 |  |

Open activities the removals would leave without a predecessor or a successor: 0.

## Question

Apply the links to add and the links to remove listed above? Answer yes to apply them, or name the links to leave out. A section that has nothing to add or remove applies nothing.
