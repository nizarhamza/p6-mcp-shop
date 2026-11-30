# Fields of Calendar review

Generated from reference/spec.json by the catalog build. Each slot of reference/report.md is copied from one field of one call; write it in its format, never compute it.

## Calls

1. cc = p6_calendar_check(project="{project}", limit=20): the calendars the project uses checked over the years of the schedule: findings, counts per kind and severity, calendars.
2. cal = p6_list_calendars(project="{project}", limit=10): the project calendar and its activities' calendars as stored: hours per day, work week, exceptions.

## Formats

- text: the value as returned
- int: the whole number, a comma between thousands: 1,227
- date: the first 10 characters: YYYY-MM-DD
- datetime: the first 16 characters: YYYY-MM-DD HH:MM
- n0: the number as written in the result rounded to a whole number, halves away from zero, a comma between thousands: 12,345
- n1: the same to 1 decimal: 12,345.6 (-104274.95 gives -104,275.0)
- n2: the same to 2 decimals: 12,345.67
- pct1: the same to 1 decimal, then %: 49.7%
- flag: yes for true, no for false
- id_name: the two fields joined: ID - Name (the ID alone when the name is null, the none text when the ID is null)
- list: the items of the list in their order, joined by a comma and a space: in_progress, finishing
- A null value is written as the slot's or column's none text (n/a unless stated).
- [if: slot] is true for true, a number other than 0, a text or list that is not empty.

## Arguments

- {project}: Project ID as shown in P6, as given

## Units

- h: hours
- count: a count

## Slots

| Slot | Field (call.path) | Unit | Format | None | Meaning |
|-|-|-|-|-|-|
| data_date | cc.schedule_state.data_date |  | date | n/a | data date |
| last_f9 | cc.schedule_state.last_schedule_date |  | datetime | n/a | last schedule run (F9) in P6 |
| stale | cc.schedule_state.stale |  | flag | n/a | changed by this server after the last F9 |
| year_from | cc.span.from_year |  | text | n/a | first year checked |
| year_to | cc.span.to_year |  | text | n/a | last year checked |
| span | cc.span.basis |  | text | n/a | dates the years checked come from |
| found | cc.total | count | int | n/a | calendar findings |
| errors | cc.by_severity.error | count | int | n/a | findings of severity error |
| warnings | cc.by_severity.warning | count | int | n/a | findings of severity warning |
| infos | cc.by_severity.info | count | int | n/a | findings of severity info |
| holiday_worked | cc.counts.project_holiday_worked | count | int | n/a | holidays of the project calendar that another calendar works |
| holiday_missing | cc.counts.holiday_not_in_project | count | int | n/a | holidays of another calendar that the project calendar works |
| no_exc_year | cc.counts.no_exceptions_in_year | count | int | n/a | calendar years without any exception date |
| day_stale | cc.counts.day_hours_stale | count | int | n/a | calendars whose hours per day differ from the work week |
| week_stale | cc.counts.week_hours_stale | count | int | n/a | calendars whose stored hours per week differ from the work week |
| week_differs | cc.counts.work_week_differs | count | int | n/a | calendars whose work week differs from the project calendar's |
| rsrc_dep | cc.counts.rsrc_dep_no_calendar | count | int | n/a | open resource dependent activities with a resource without a usable calendar |

## Table calendars

Project calendar first, then activity, resource and base calendars, by name.

Rows: cc.calendars, in the order returned, at most 10 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 10 items, add the line: Only the first 10 calendars are shown.
No rows: write 'No calendar is used.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Calendar | name |  | text | n/a |  |
| Type | type |  | text | n/a |  |
| Used as | roles |  | list | n/a |  |
| Activities | activities | count | int | n/a |  |
| Open activities | open_activities | count | int | n/a |  |
| Resource assignments | resource_assignments | count | int | n/a |  |
| Hours per day (h) | hours_per_day | h | n1 | n/a |  |
| Work week (h) | week_hours | h | n1 | n/a |  |
| Holidays in the years checked | holidays_in_span | count | int | n/a |  |
| Findings | findings | count | int | n/a |  |

## Table kinds

Findings per kind, every kind.

Rows: cc.counts, in the order returned, at most 11 (a dict gives one row per item: its key is _key, a plain value _value).
When the list holds more than 11 items, add the line: Only the first 11 kinds are shown.
No rows: write 'No calendar check.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Finding | _key |  | text | n/a |  |
| Count | _value | count | int | n/a |  |

## Table findings

By severity, kind, calendar, date or year, Activity ID.

Rows: cc.rows, in the order returned, at most 20.
When cc.next_offset is not null, add the line: Showing the first <returned> of <total> calendar findings. (returned and total of cc).
No rows: write 'No calendar finding.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Severity | severity |  | text | n/a |  |
| Finding | kind |  | text | n/a |  |
| Calendar | calendar |  | text | n/a |  |
| Date | date |  | date |  |  |
| Year | year |  | text |  |  |
| Activity | task_code + task_name |  | id_name |  |  |
| Detail | detail |  | text | n/a |  |

## Table context

The project calendar and its activities' calendars, most activities first.

Rows: cal.rows, in the order returned, at most 10.
When cal.next_offset is not null, add the line: Showing the first <returned> of <total> calendars. (returned and total of cal).
No rows: write 'No calendar.' instead of the table (nothing when the call failed).

| Column | Field (row path) | Unit | Format | None | In totals row |
|-|-|-|-|-|-|
| Calendar | name |  | text | n/a |  |
| Type | type |  | text | n/a |  |
| Project default | project_default |  | flag | n/a |  |
| Activities | activities | count | int | n/a |  |
| Hours per day (h) | hours_per_day | h | n1 | n/a |  |
| Work week (h) | week_hours | h | n1 | n/a |  |
| Exception dates | exceptions.total | count | int | n/a |  |
| Non-work dates | exceptions.non_work | count | int | n/a |  |

## Cross-checks (equal values)

- same project in both calls: cc.project = cal.project
