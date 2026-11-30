# Calendar review of {project}

Data date {data_date}, last schedule run (F9) {last_f9}. Read only: nothing was written to the database. No tool of the app changes a calendar: every proposal below is for the planner to make in P6.

[if: stale]
Warning: this project was changed after its last F9. Its dates and float are out of date until it is rescheduled in P6 (F9); the calendar findings are not.
[end if]

## Calendars used

The calendars the project uses (project, activity and resource calendars, and their base calendars), checked over the years {year_from} to {year_to} ({span}). Holidays are exception dates without working time on a weekday the calendar's work week works.

[table: calendars]

## Findings

Findings: {found} (errors {errors}, warnings {warnings}, information {infos}). Holiday gaps are project_holiday_worked (a holiday of the project calendar that another calendar works) and holiday_not_in_project (the reverse); no_exceptions_in_year is a year without any holiday or changed hours; work_week_differs is a work week other than the project calendar's; day_hours_stale is an hours per day that does not match the work week (durations and float in days use it).

[table: kinds]

[table: findings]

## The project's calendars in P6

The project calendar and the calendars its activities use, as stored. Exception dates count every holiday and changed working day of the calendar, inherited ones included.

[table: context]

## Proposals

Only the proposals that apply. Make them in P6 (Enterprise, Calendars), then reschedule (F9) and run this review again.

[if: errors]
- Calendar errors: {errors}. Fix the missing, unreadable or empty calendars first: the dates computed on them cannot be trusted.
[end if]
[if: holiday_worked]
- Holidays of the project calendar that another calendar works: {holiday_worked}. If the work stops on those days, add them as non-work exceptions to the calendar named in the findings; otherwise its activities and resources keep working on them.
[end if]
[if: holiday_missing]
- Holidays of another calendar that the project calendar works: {holiday_missing}. Agree with the planner whether the project calendar should have them too.
[end if]
[if: no_exc_year]
- Calendar years without any holiday or exception: {no_exc_year}. Enter the holidays of those years in the calendars named (often a calendar copied before that year's holidays were entered).
[end if]
[if: day_stale]
- Hours per day that do not match the work week: {day_stale}. Set the calendar's hours per day to its work week's day hours: durations and float in days are converted with the stored value.
[end if]
[if: week_stale]
- Stored hours per week that differ from the work week: {week_stale}. Update the stored value (it is not used to schedule).
[end if]
[if: week_differs]
- Work weeks other than the project calendar's: {week_differs}. Check that each one is intended (a six-day crew, a plant that runs every day) and used by the right activities and resources.
[end if]
[if: rsrc_dep]
- Open resource dependent activities whose resources have no usable calendar: {rsrc_dep}. Give those resources a calendar.
[end if]
[if not: found]
- No finding: nothing to change in the calendars this project uses.
[end if]
[if: stale]
- Reschedule the project in P6 (F9): it was changed after its last F9.
[end if]
