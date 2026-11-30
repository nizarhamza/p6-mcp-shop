# Calendar review of DEMO-SS225

Data date 2026-10-26, last schedule run (F9) 2026-10-26 17:30. Read only: nothing was written to the database. No tool of the app changes a calendar: every proposal below is for the planner to make in P6.

## Calendars used

The calendars the project uses (project, activity and resource calendars, and their base calendars), checked over the years 2026 to 2027 (data date 2026-10-26 to scheduled finish 2027-10-05). Holidays are exception dates without working time on a weekday the calendar's work week works.

| Calendar | Type | Used as | Activities | Open activities | Resource assignments | Hours per day (h) | Work week (h) | Holidays in the years checked | Findings |
|-|-|-|-|-|-|-|-|-|-|
| DEMO 5-Day Workweek 8h | CA_Project | project, activity | 214 | 75 | 0 | 8.0 | 40.0 | 18 | 0 |
| DEMO site resources 5-Day | CA_Rsrc | resource | 0 | 0 | 8 | 10.0 | 40.0 | 12 | 8 |

## Findings

Findings: 8 (errors 0, warnings 8, information 0). Holiday gaps are project_holiday_worked (a holiday of the project calendar that another calendar works) and holiday_not_in_project (the reverse); no_exceptions_in_year is a year without any holiday or changed hours; work_week_differs is a work week other than the project calendar's; day_hours_stale is an hours per day that does not match the work week (durations and float in days use it).

| Finding | Count |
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

| Severity | Finding | Calendar | Date | Year | Activity | Detail |
|-|-|-|-|-|-|-|
| warning | project_holiday_worked | DEMO site resources 5-Day | 2027-01-01 |  |  | Fri 2027-01-01 is a holiday of the project calendar 'DEMO 5-Day Workweek 8h'; this calendar works 8 h that day. |
| warning | project_holiday_worked | DEMO site resources 5-Day | 2027-03-29 |  |  | Mon 2027-03-29 is a holiday of the project calendar 'DEMO 5-Day Workweek 8h'; this calendar works 8 h that day. |
| warning | project_holiday_worked | DEMO site resources 5-Day | 2027-05-06 |  |  | Thu 2027-05-06 is a holiday of the project calendar 'DEMO 5-Day Workweek 8h'; this calendar works 8 h that day. |
| warning | project_holiday_worked | DEMO site resources 5-Day | 2027-05-17 |  |  | Mon 2027-05-17 is a holiday of the project calendar 'DEMO 5-Day Workweek 8h'; this calendar works 8 h that day. |
| warning | project_holiday_worked | DEMO site resources 5-Day | 2027-07-14 |  |  | Wed 2027-07-14 is a holiday of the project calendar 'DEMO 5-Day Workweek 8h'; this calendar works 8 h that day. |
| warning | project_holiday_worked | DEMO site resources 5-Day | 2027-11-11 |  |  | Thu 2027-11-11 is a holiday of the project calendar 'DEMO 5-Day Workweek 8h'; this calendar works 8 h that day. |
| warning | no_exceptions_in_year | DEMO site resources 5-Day |  | 2027 |  | No exception date (holiday or changed hours) in 2027. |
| warning | day_hours_stale | DEMO site resources 5-Day |  |  |  | Hours per day is 10 but the work days have 8 h (average 8 h): durations and float in days use the stored value. |

## The project's calendars in P6

The project calendar and the calendars its activities use, as stored. Exception dates count every holiday and changed working day of the calendar, inherited ones included.

| Calendar | Type | Project default | Activities | Hours per day (h) | Work week (h) | Exception dates | Non-work dates |
|-|-|-|-|-|-|-|-|
| DEMO 5-Day Workweek 8h | CA_Project | yes | 214 | 8.0 | 40.0 | 18 | 18 |

## Proposals

Only the proposals that apply. Make them in P6 (Enterprise, Calendars), then reschedule (F9) and run this review again.

- Holidays of the project calendar that another calendar works: 6. If the work stops on those days, add them as non-work exceptions to the calendar named in the findings; otherwise its activities and resources keep working on them.
- Calendar years without any holiday or exception: 1. Enter the holidays of those years in the calendars named (often a calendar copied before that year's holidays were entered).
- Hours per day that do not match the work week: 1. Set the calendar's hours per day to its work week's day hours: durations and float in days are converted with the stored value.
