# Resource loading review of DEMO-SS225

Data date 2026-10-26, last schedule run (F9) 2026-10-26 17:30. Read only: nothing was written to the database.

## Summary

- Resources with assignments: 15, of which material: 1. Resource periods loaded: 140.
- Over-allocated resource periods: 1, on 1 resources.
- Labor and nonlabor resources without a limit (no max units or no calendar), never flagged as over-allocated: DM-BUILD, DM-BUYER, DM-CIVIL, DM-COMLEAD, DM-COMTEC, DM-DESIGN, DM-ELEC, DM-LABOR, DM-QAQC, DM-REVIEW, DM-SUPV, DM-SUPV2.

Load = actual (up to the data date) + remaining, spread over the working time of each assignment's calendar. Available = working hours of the resource's calendar x its max units per hour. Labor and nonlabor quantities are hours; material quantities are in the material's own unit and have no limit.

## By resource

| Resource | Kind | Unit | Budget | Actual | Remaining | At completion | Max units/h | Peak period | Peak load | Available at peak | Peak load % | Over-allocated periods |
|-|-|-|-|-|-|-|-|-|-|-|-|-|
| DM-BUILD - Demo building trades crew | labor | h | 13,200.0 | 4,580.3 | 9,120.0 | 13,700.3 | n/a | 2026-10 | 3,414.2 | n/a | n/a | no limit |
| DM-BUYER - Demo buyers | labor | h | 2,520.0 | 3,049.7 | 0.0 | 3,049.7 | n/a | 2026-05 | 1,506.2 | n/a | n/a | no limit |
| DM-CIVIL - Demo concrete crew | labor | h | 9,920.0 | 12,982.7 | 0.0 | 12,982.7 | n/a | 2026-08 | 7,302.0 | n/a | n/a | no limit |
| DM-COMLEAD - Demo lead commissioning engineers | labor | h | 1,256.0 | 0.0 | 1,256.0 | 1,256.0 | n/a | 2027-06 | 408.0 | n/a | n/a | no limit |
| DM-COMTEC - Demo commissioning technicians | labor | h | 3,768.0 | 0.0 | 3,768.0 | 3,768.0 | n/a | 2027-06 | 1,224.0 | n/a | n/a | no limit |
| DM-CRANE - Demo 80 t mobile crane | nonlabor | h | 760.0 | 0.0 | 760.0 | 760.0 | 1.00 | 2027-06 | 248.0 | 176.0 | 140.9% | 1 |
| DM-DESIGN - Demo design engineers | labor | h | 5,360.0 | 6,127.0 | 0.0 | 6,127.0 | n/a | 2026-03 | 1,925.6 | n/a | n/a | no limit |
| DM-ELEC - Demo electricians | labor | h | 20,544.0 | 0.0 | 20,544.0 | 20,544.0 | n/a | 2027-04 | 4,112.0 | n/a | n/a | no limit |
| DM-LABOR - Demo site labor crew | labor | h | 5,520.0 | 5,945.9 | 912.0 | 6,857.9 | n/a | 2026-04 | 1,627.5 | n/a | n/a | no limit |
| DM-PM - Demo project managers | labor | h | 360.0 | 513.1 | 0.0 | 513.1 | 3.00 | 2026-02 | 385.9 | 480.0 | 80.4% | 0 |
| DM-QAQC - Demo factory inspectors | labor | h | 400.0 | 250.6 | 168.0 | 418.6 | n/a | 2026-10 | 190.3 | n/a | n/a | no limit |
| DM-REVIEW - Demo engineering reviewers | labor | h | 3,420.0 | 3,775.8 | 240.0 | 4,015.8 | n/a | 2026-06 | 1,090.4 | n/a | n/a | no limit |
| DM-SUPV - Demo site supervisors | labor | h | 5,624.0 | 3,170.3 | 3,208.0 | 6,378.3 | n/a | 2026-08 | 1,102.2 | n/a | n/a | no limit |
| DM-SUPV2 - Demo assistant supervisors | labor | h | 960.0 | 0.0 | 960.0 | 960.0 | n/a | 2027-05 | 264.0 | n/a | n/a | no limit |
| DM-CABLE - Demo cables (m) | material | n/a | 20,400.0 | 0.0 | 20,400.0 | 20,400.0 | n/a | 2027-04 | 10,800.0 | n/a | n/a | no limit |

## Over-allocated periods

| Resource | Period | Load | Available | Load % | Over by |
|-|-|-|-|-|-|
| DM-CRANE - Demo 80 t mobile crane | 2027-06 | 248.0 | 176.0 | 140.9% | 72.0 |

## Actions

Only the actions that apply:

- Over-allocated resource periods: 1, on 1 resources. Level these resources or review their max units and calendars with the planner.
- Resources without a limit: DM-BUILD, DM-BUYER, DM-CIVIL, DM-COMLEAD, DM-COMTEC, DM-DESIGN, DM-ELEC, DM-LABOR, DM-QAQC, DM-REVIEW, DM-SUPV, DM-SUPV2. Enter their max units per hour and calendar in P6 to check their loading.
