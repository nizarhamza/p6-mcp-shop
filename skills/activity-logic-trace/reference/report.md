# Logic trace of {task_code} - {act_name}

Project {project}. Data date {data_date}, last schedule run (F9) {last_f9}. Every date and float comes from that run; this trace changed nothing in the database.

[if: stale]
Warning: this project was changed after its last F9. The stored dates and float, and so the driving links and the float origin, are out of date until it is rescheduled in P6 (F9).
[end if]

## The activity

- {task_code} - {act_name}: type {act_type}, status {act_status}, WBS {act_wbs}, calendar {act_calendar}.
- Actual start: {act_actual_start}.
[if: act_cstr]
- Constraint: {act_cstr}, {act_cstr_date}.
[end if]
[if not: act_cstr]
- No constraint.
[end if]
- Early start {act_es}, early finish {act_ef}; late start {act_ls}, late finish {act_lf}.
- Remaining duration {act_rem_d} d, total float {act_tf} d, free float {act_ff} d; on the longest path: {act_longest}.
- Predecessors: {n_pred}; successors: {n_succ}. Lag days are converted on the {lag_basis}.

## Predecessors

[table: preds]

## Successors

[table: succs]

## What drives its early dates

A predecessor drives when its link has no gap on the early dates of the last F9 (completed predecessors are left out). Level 0 is the activity; each row names the activity it drives.

[table: drivers]

Each driving chain starts from:

[table: roots]

## What sets its late dates

[if: fo_error]
The float origin is not available: {fo_error}
[end if]

[if: origin_type]
Late gap of each successor link (0 = the link sets the late dates of {task_code}):

[table: gaps]

The chain of successors that set the late dates, up to the source:

[table: chain]

## Where its float comes from

Origin of the late dates: {origin_type}, at {origin_activity}, date {origin_date}. Project must finish by {must_finish}; project finish of the last F9 {project_finish}.

{explanation}
[end if]

## Next step

This trace only reads. To change what drives this activity or where its float comes from, change the logic, durations or constraints in P6 (or ask the AI for a relationship edit: a dry run first, applied only after your explicit yes), then reschedule the project in P6 (F9) and trace it again.
